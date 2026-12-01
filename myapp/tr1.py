# import os
# import torch
# import numpy as np
# from PIL import Image
# from facenet_pytorch import MTCNN, InceptionResnetV1
# import pickle
# from tqdm import tqdm
# from sklearn.model_selection import train_test_split
# import random

# class FaceRecognitionTrainer:
#     def __init__(self, dataset_path, model_save_path='face_recognition_model.pkl', 
#                  train_ratio=0.7, val_ratio=0.15, test_ratio=0.15, random_seed=42):
#         """
#         Initialize trainer with data splitting
        
#         Args:
#             dataset_path: Path to dataset
#             model_save_path: Where to save the model
#             train_ratio: Ratio for training data (default 70%)
#             val_ratio: Ratio for validation data (default 15%)
#             test_ratio: Ratio for test data (default 15%)
#             random_seed: For reproducible splits
#         """
#         self.dataset_path = dataset_path
#         self.model_save_path = model_save_path
#         self.train_ratio = train_ratio
#         self.val_ratio = val_ratio
#         self.test_ratio = test_ratio
        
#         # Set random seeds for reproducibility
#         random.seed(random_seed)
#         np.random.seed(random_seed)
#         torch.manual_seed(random_seed)
        
#         # Initialize MTCNN for face detection
#         self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
#         print(f"Using device: {self.device}")
        
#         self.mtcnn = MTCNN(
#             image_size=160, 
#             margin=0, 
#             min_face_size=20,
#             thresholds=[0.6, 0.7, 0.7],
#             factor=0.709,
#             post_process=True,
#             device=self.device
#         )
        
#         # Initialize InceptionResnetV1 for face recognition
#         self.resnet = InceptionResnetV1(pretrained='vggface2').eval().to(self.device)
        
#         # Data storage
#         self.train_embeddings = {'Criminal': {}, 'Familiar': {}, 'Missing': {}}
#         self.val_data = []
#         self.test_data = []
        
#     def extract_face_embedding(self, image_path):
#         """Extract face embedding from an image"""
#         try:
#             img = Image.open(image_path).convert('RGB')
#             face = self.mtcnn(img)
            
#             if face is None:
#                 return None
            
#             face = face.unsqueeze(0).to(self.device)
#             with torch.no_grad():
#                 embedding = self.resnet(face).cpu().numpy()[0]
            
#             return embedding
#         except Exception as e:
#             print(f"Error processing {image_path}: {str(e)}")
#             return None
    
#     def split_data(self, image_paths):
#         """Split image paths into train, validation, and test sets"""
#         # First split: separate test set
#         train_val, test = train_test_split(
#             image_paths, 
#             test_size=self.test_ratio, 
#             random_state=42
#         )
        
#         # Second split: separate validation from training
#         val_size = self.val_ratio / (self.train_ratio + self.val_ratio)
#         train, val = train_test_split(
#             train_val, 
#             test_size=val_size, 
#             random_state=42
#         )
        
#         return train, val, test
    
#     def train(self):
#         """Train the model with train/val/test split"""
#         categories = ['Criminal', 'Familiar', 'Missing']
        
#         print("\n" + "="*60)
#         print("PHASE 1: DATA COLLECTION AND SPLITTING")
#         print("="*60)
        
#         all_stats = {
#             'total_images': 0,
#             'train_images': 0,
#             'val_images': 0,
#             'test_images': 0,
#             'failed_images': 0
#         }
        
#         for category in categories:
#             category_path = os.path.join(self.dataset_path, category)
            
#             if not os.path.exists(category_path):
#                 print(f"Warning: {category_path} does not exist")
#                 continue
            
#             print(f"\n📁 Processing {category} category...")
            
#             persons = [d for d in os.listdir(category_path) 
#                       if os.path.isdir(os.path.join(category_path, d))]
            
#             for person in persons:
#                 person_path = os.path.join(category_path, person)
#                 print(f"\n  👤 Processing {person}...")
                
#                 # Get all images
#                 image_files = [os.path.join(person_path, f) 
#                              for f in os.listdir(person_path) 
#                              if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
                
#                 if len(image_files) < 3:
#                     print(f"  ⚠️  Warning: Only {len(image_files)} images found. Need at least 3 for proper split.")
#                     continue
                
#                 all_stats['total_images'] += len(image_files)
                
#                 # Split into train, val, test
#                 train_imgs, val_imgs, test_imgs = self.split_data(image_files)
                
#                 print(f"    Split: {len(train_imgs)} train | {len(val_imgs)} val | {len(test_imgs)} test")
                
#                 # Process training images
#                 train_embeddings = []
#                 for img_path in tqdm(train_imgs, desc="    Extracting train embeddings"):
#                     embedding = self.extract_face_embedding(img_path)
#                     if embedding is not None:
#                         train_embeddings.append(embedding)
#                         all_stats['train_images'] += 1
#                     else:
#                         all_stats['failed_images'] += 1
                
#                 if train_embeddings:
#                     # Average embeddings for training
#                     avg_embedding = np.mean(train_embeddings, axis=0)
#                     self.train_embeddings[category][person] = avg_embedding
#                     print(f"    ✓ Stored {len(train_embeddings)} train embeddings")
                
#                 # Process validation images
#                 for img_path in val_imgs:
#                     embedding = self.extract_face_embedding(img_path)
#                     if embedding is not None:
#                         self.val_data.append({
#                             'embedding': embedding,
#                             'person': person,
#                             'category': category
#                         })
#                         all_stats['val_images'] += 1
#                     else:
#                         all_stats['failed_images'] += 1
                
#                 # Process test images
#                 for img_path in test_imgs:
#                     embedding = self.extract_face_embedding(img_path)
#                     if embedding is not None:
#                         self.test_data.append({
#                             'embedding': embedding,
#                             'person': person,
#                             'category': category
#                         })
#                         all_stats['test_images'] += 1
#                     else:
#                         all_stats['failed_images'] += 1
        
#         print("\n" + "="*60)
#         print("DATA COLLECTION SUMMARY")
#         print("="*60)
#         print(f"Total images found: {all_stats['total_images']}")
#         print(f"Training images: {all_stats['train_images']} ({all_stats['train_images']/all_stats['total_images']*100:.1f}%)")
#         print(f"Validation images: {all_stats['val_images']} ({all_stats['val_images']/all_stats['total_images']*100:.1f}%)")
#         print(f"Test images: {all_stats['test_images']} ({all_stats['test_images']/all_stats['total_images']*100:.1f}%)")
#         print(f"Failed to process: {all_stats['failed_images']}")
        
#         # Evaluate on validation and test sets
#         print("\n" + "="*60)
#         print("PHASE 2: MODEL EVALUATION")
#         print("="*60)
        
#         val_accuracy = self.evaluate(self.val_data, "VALIDATION")
#         test_accuracy = self.evaluate(self.test_data, "TEST")
        
#         # Calculate training "accuracy" (how well training data matches itself)
#         train_data = []
#         for category, persons in self.train_embeddings.items():
#             for person, embedding in persons.items():
#                 train_data.append({
#                     'embedding': embedding,
#                     'person': person,
#                     'category': category
#                 })
#         train_accuracy = self.evaluate(train_data, "TRAINING (reference)")
        
#         # Save the model
#         self.save_model()
        
#         # Print final summary
#         print("\n" + "="*60)
#         print("FINAL ACCURACY SUMMARY")
#         print("="*60)
#         print(f"Training Accuracy:   {train_accuracy:.2f}%")
#         print(f"Validation Accuracy: {val_accuracy:.2f}%")
#         print(f"Test Accuracy:       {test_accuracy:.2f}%")
#         print("="*60)
        
#         # Check for overfitting
#         if train_accuracy > val_accuracy + 10:
#             print("\n⚠️  WARNING: Possible overfitting detected!")
#             print(f"   Training accuracy is {train_accuracy - val_accuracy:.1f}% higher than validation.")
#             print("   Recommendations:")
#             print("   - Add more training images per person")
#             print("   - Ensure diverse lighting and angles in training data")
#         elif val_accuracy >= train_accuracy - 5:
#             print("\n✅ Good generalization! Model is not overfitting.")
        
#         return self.train_embeddings
    
#     def evaluate(self, dataset, dataset_name):
#         """Evaluate accuracy on a dataset"""
#         if not dataset:
#             print(f"\n{dataset_name} SET: No data available")
#             return 0.0
        
#         print(f"\n{dataset_name} SET EVALUATION")
#         print("-" * 40)
        
#         correct = 0
#         total = len(dataset)
        
#         # Per-category and per-person statistics
#         category_stats = {}
#         person_stats = {}
#         confusion_data = []
        
#         for item in dataset:
#             embedding = item['embedding']
#             true_person = item['person']
#             true_category = item['category']
            
#             # Find best match
#             pred_person, pred_category, distance = self.find_match(embedding)
            
#             # Track statistics
#             if true_category not in category_stats:
#                 category_stats[true_category] = {'correct': 0, 'total': 0}
#             category_stats[true_category]['total'] += 1
            
#             if true_person not in person_stats:
#                 person_stats[true_person] = {'correct': 0, 'total': 0}
#             person_stats[true_person]['total'] += 1
            
#             # Check if prediction is correct
#             if pred_person == true_person and pred_category == true_category:
#                 correct += 1
#                 category_stats[true_category]['correct'] += 1
#                 person_stats[true_person]['correct'] += 1
#             else:
#                 confusion_data.append({
#                     'true': f"{true_category}/{true_person}",
#                     'predicted': f"{pred_category}/{pred_person}" if pred_category else "Unknown",
#                     'distance': distance
#                 })
        
#         # Calculate overall accuracy
#         accuracy = (correct / total) * 100 if total > 0 else 0
        
#         print(f"Overall Accuracy: {correct}/{total} = {accuracy:.2f}%")
        
#         # Per-category accuracy
#         print("\nPer-Category Accuracy:")
#         for category, stats in category_stats.items():
#             cat_acc = (stats['correct'] / stats['total']) * 100
#             print(f"  {category:12s}: {stats['correct']}/{stats['total']} = {cat_acc:.2f}%")
        
#         # Per-person accuracy
#         print("\nPer-Person Accuracy:")
#         for person, stats in sorted(person_stats.items()):
#             person_acc = (stats['correct'] / stats['total']) * 100
#             print(f"  {person:12s}: {stats['correct']}/{stats['total']} = {person_acc:.2f}%")
        
#         # Show misclassifications
#         if confusion_data and len(confusion_data) <= 10:
#             print("\nMisclassifications:")
#             for item in confusion_data:
#                 print(f"  True: {item['true']:20s} → Predicted: {item['predicted']:20s} (dist: {item['distance']:.3f})")
#         elif confusion_data:
#             print(f"\n{len(confusion_data)} misclassifications occurred (showing first 5):")
#             for item in confusion_data[:5]:
#                 print(f"  True: {item['true']:20s} → Predicted: {item['predicted']:20s} (dist: {item['distance']:.3f})")
        
#         return accuracy
    
#     def find_match(self, embedding, threshold=0.6):
#         """Find the best match for a given embedding"""
#         best_match = None
#         best_category = None
#         min_distance = float('inf')
        
#         for category, persons in self.train_embeddings.items():
#             for person_name, person_embedding in persons.items():
#                 distance = np.linalg.norm(embedding - person_embedding)
                
#                 if distance < min_distance:
#                     min_distance = distance
#                     best_match = person_name
#                     best_category = category
        
#         if min_distance < threshold:
#             return best_match, best_category, min_distance
#         else:
#             return "Unknown", None, min_distance
    
#     def save_model(self):
#         """Save the embeddings database and metadata"""
#         model_data = {
#             'embeddings': self.train_embeddings,
#             'val_data': self.val_data,
#             'test_data': self.test_data,
#             'train_ratio': self.train_ratio,
#             'val_ratio': self.val_ratio,
#             'test_ratio': self.test_ratio
#         }
        
#         with open(self.model_save_path, 'wb') as f:
#             pickle.dump(model_data, f)
#         print(f"\n✓ Model saved to {self.model_save_path}")
        
#         # Print training data summary
#         print("\nTraining Data Summary:")
#         for category, persons in self.train_embeddings.items():
#             print(f"  {category}: {len(persons)} persons")
#             for person in persons.keys():
#                 print(f"    - {person}")

# if __name__ == "__main__":
#     # Configuration
#     DATASET_PATH = "/Users/shijojohn/Downloads/Face/dataset"
#     MODEL_SAVE_PATH = "face_recognition_model.pkl"
    
#     # Create trainer with 70% train, 15% validation, 15% test
#     trainer = FaceRecognitionTrainer(
#         DATASET_PATH, 
#         MODEL_SAVE_PATH,
#         train_ratio=0.70,
#         val_ratio=0.15,
#         test_ratio=0.15,
#         random_seed=42  # For reproducible results
#     )
    
#     print("="*60)
#     print("FACE RECOGNITION TRAINING WITH PROPER VALIDATION")
#     print("="*60)
#     print(f"Dataset: {DATASET_PATH}")
#     print(f"Split: 70% train, 15% validation, 15% test")
#     print("="*60)
    
#     # Train the model
#     trainer.train()
    
#     print("\n✅ Training completed successfully!")
#     print("\nNext step: Run face_recognition_detect.py to test the model")



# Final Training Code  

import os
import torch
import numpy as np
from PIL import Image
from facenet_pytorch import MTCNN, InceptionResnetV1
import pickle
from tqdm import tqdm
from sklearn.model_selection import train_test_split
import random

class IncrementalFaceTrainer:
    def __init__(self, model_path='inc_face_recognition_model.pkl', random_seed=42):
        """
        Initialize incremental trainer
        
        Args:
            model_path: Path to existing model file
            random_seed: For reproducible splits
        """
        self.model_path = model_path
        
        # Set random seeds
        random.seed(random_seed)
        np.random.seed(random_seed)
        torch.manual_seed(random_seed)
        
        # Initialize MTCNN and InceptionResnetV1
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        print(f"Using device: {self.device}")
        
        self.mtcnn = MTCNN(
            image_size=160, 
            margin=0, 
            min_face_size=20,
            thresholds=[0.6, 0.7, 0.7],
            factor=0.709,
            post_process=True,
            device=self.device
        )
        
        self.resnet = InceptionResnetV1(pretrained='vggface2').eval().to(self.device)
        
        # Load existing model
        self.load_existing_model()
    
    def load_existing_model(self):
        """Load existing model or create new structure"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            if isinstance(model_data, dict) and 'embeddings' in model_data:
                self.train_embeddings = model_data['embeddings']
                self.val_data = model_data.get('val_data', [])
                self.test_data = model_data.get('test_data', [])
                self.train_ratio = model_data.get('train_ratio', 0.7)
                self.val_ratio = model_data.get('val_ratio', 0.15)
                self.test_ratio = model_data.get('test_ratio', 0.15)
                print(f"✓ Loaded existing model from {self.model_path}")
            else:
                self.train_embeddings = model_data
                self.val_data = []
                self.test_data = []
                self.train_ratio = 0.7
                self.val_ratio = 0.15
                self.test_ratio = 0.15
                print(f"✓ Loaded existing model (legacy format)")
            
            print("\nExisting persons in model:")
            for category, persons in self.train_embeddings.items():
                print(f"  {category}: {list(persons.keys())}")
        else:
            print("No existing model found. Creating new model structure.")
            self.train_embeddings = {'Criminal': {}, 'Familiar': {}, 'Missing': {}}
            self.val_data = []
            self.test_data = []
            self.train_ratio = 0.7
            self.val_ratio = 0.15
            self.test_ratio = 0.15
    
    def extract_face_embedding(self, image_path):
        """Extract face embedding from an image"""
        try:
            img = Image.open(image_path).convert('RGB')
            face = self.mtcnn(img)
            
            if face is None:
                return None
            
            face = face.unsqueeze(0).to(self.device)
            with torch.no_grad():
                embedding = self.resnet(face).cpu().numpy()[0]
            
            return embedding
        except Exception as e:
            print(f"Error processing {image_path}: {str(e)}")
            return None
    
    def split_data(self, image_paths):
        """Split image paths into train, validation, and test sets"""
        train_val, test = train_test_split(
            image_paths, 
            test_size=self.test_ratio, 
            random_state=42
        )
        
        val_size = self.val_ratio / (self.train_ratio + self.val_ratio)
        train, val = train_test_split(
            train_val, 
            test_size=val_size, 
            random_state=42
        )
        
        return train, val, test
    
    def add_new_person(self, category, person_name, person_folder):
        """
        Add a completely new person to the model
        
        Args:
            category: 'Criminal', 'Familiar', or 'Missing'
            person_name: Name of the person
            person_folder: Path to folder containing person's images
        """
        print(f"\n{'='*60}")
        print(f"ADDING NEW PERSON: {person_name} ({category})")
        print(f"{'='*60}")
        
        if category not in self.train_embeddings:
            print(f"Error: Invalid category '{category}'. Must be Criminal, Familiar, or Missing.")
            return False
        
        if person_name in self.train_embeddings[category]:
            print(f"⚠️  Warning: {person_name} already exists in {category}.")
            response = input("Do you want to update this person? (y/n): ").strip().lower()
            if response != 'y':
                return False
            print(f"Updating {person_name}...")
        
        # Get all images
        if not os.path.exists(person_folder):
            print(f"Error: Folder '{person_folder}' does not exist.")
            return False
        
        image_files = [os.path.join(person_folder, f) 
                      for f in os.listdir(person_folder) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if len(image_files) < 3:
            print(f"⚠️  Warning: Only {len(image_files)} images found. Recommended: at least 5 images.")
            response = input("Continue anyway? (y/n): ").strip().lower()
            if response != 'y':
                return False
        
        print(f"Found {len(image_files)} images")
        
        # Split data
        train_imgs, val_imgs, test_imgs = self.split_data(image_files)
        print(f"Split: {len(train_imgs)} train | {len(val_imgs)} val | {len(test_imgs)} test")
        
        # Process training images
        train_embeddings = []
        print("\nExtracting training embeddings...")
        for img_path in tqdm(train_imgs):
            embedding = self.extract_face_embedding(img_path)
            if embedding is not None:
                train_embeddings.append(embedding)
        
        if not train_embeddings:
            print("❌ Error: No valid face embeddings extracted.")
            return False
        
        # Average embeddings
        avg_embedding = np.mean(train_embeddings, axis=0)
        self.train_embeddings[category][person_name] = avg_embedding
        print(f"✓ Stored {len(train_embeddings)} train embeddings for {person_name}")
        
        # Remove old validation/test data for this person (if updating)
        self.val_data = [d for d in self.val_data if d['person'] != person_name]
        self.test_data = [d for d in self.test_data if d['person'] != person_name]
        
        # Process validation images
        for img_path in val_imgs:
            embedding = self.extract_face_embedding(img_path)
            if embedding is not None:
                self.val_data.append({
                    'embedding': embedding,
                    'person': person_name,
                    'category': category
                })
        
        # Process test images
        for img_path in test_imgs:
            embedding = self.extract_face_embedding(img_path)
            if embedding is not None:
                self.test_data.append({
                    'embedding': embedding,
                    'person': person_name,
                    'category': category
                })
        
        print(f"✓ Successfully added {person_name} to {category}")
        return True
    
    def add_images_to_existing_person(self, category, person_name, new_images_folder):
        """
        Add more images to an existing person (improves accuracy)
        
        Args:
            category: 'Criminal', 'Familiar', or 'Missing'
            person_name: Name of existing person
            new_images_folder: Path to folder with new images
        """
        print(f"\n{'='*60}")
        print(f"ADDING IMAGES TO EXISTING PERSON: {person_name} ({category})")
        print(f"{'='*60}")
        
        if category not in self.train_embeddings:
            print(f"Error: Invalid category '{category}'.")
            return False
        
        if person_name not in self.train_embeddings[category]:
            print(f"Error: {person_name} not found in {category}.")
            print(f"Available persons: {list(self.train_embeddings[category].keys())}")
            print("Use add_new_person() instead to add a new person.")
            return False
        
        # Get new images
        if not os.path.exists(new_images_folder):
            print(f"Error: Folder '{new_images_folder}' does not exist.")
            return False
        
        image_files = [os.path.join(new_images_folder, f) 
                      for f in os.listdir(new_images_folder) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not image_files:
            print("Error: No valid images found.")
            return False
        
        print(f"Found {len(image_files)} new images")
        
        # Split new data
        train_imgs, val_imgs, test_imgs = self.split_data(image_files)
        print(f"Split: {len(train_imgs)} train | {len(val_imgs)} val | {len(test_imgs)} test")
        
        # Extract embeddings from new training images
        new_embeddings = []
        print("\nExtracting embeddings from new training images...")
        for img_path in tqdm(train_imgs):
            embedding = self.extract_face_embedding(img_path)
            if embedding is not None:
                new_embeddings.append(embedding)
        
        if not new_embeddings:
            print("❌ Error: No valid face embeddings extracted from new images.")
            return False
        
        # Merge with existing embedding (weighted average)
        old_embedding = self.train_embeddings[category][person_name]
        # Assuming old embedding represents ~5 images on average
        old_weight = 5
        new_weight = len(new_embeddings)
        
        combined_embedding = (old_embedding * old_weight + 
                            np.sum(new_embeddings, axis=0)) / (old_weight + new_weight)
        
        self.train_embeddings[category][person_name] = combined_embedding
        print(f"✓ Updated embedding for {person_name} with {len(new_embeddings)} new images")
        
        # Add validation images
        for img_path in val_imgs:
            embedding = self.extract_face_embedding(img_path)
            if embedding is not None:
                self.val_data.append({
                    'embedding': embedding,
                    'person': person_name,
                    'category': category
                })
        
        # Add test images
        for img_path in test_imgs:
            embedding = self.extract_face_embedding(img_path)
            if embedding is not None:
                self.test_data.append({
                    'embedding': embedding,
                    'person': person_name,
                    'category': category
                })
        
        print(f"✓ Successfully added new images for {person_name}")
        return True
    
    def remove_person(self, category, person_name):
        """Remove a person from the model"""
        print(f"\n{'='*60}")
        print(f"REMOVING PERSON: {person_name} ({category})")
        print(f"{'='*60}")
        
        if category not in self.train_embeddings:
            print(f"Error: Invalid category '{category}'.")
            return False
        
        if person_name not in self.train_embeddings[category]:
            print(f"Error: {person_name} not found in {category}.")
            return False
        
        # Remove from training embeddings
        del self.train_embeddings[category][person_name]
        
        # Remove from validation and test data
        self.val_data = [d for d in self.val_data if d['person'] != person_name]
        self.test_data = [d for d in self.test_data if d['person'] != person_name]
        
        print(f"✓ Successfully removed {person_name} from {category}")
        return True
    
    def evaluate(self, dataset, dataset_name):
        """Evaluate accuracy on a dataset"""
        if not dataset:
            print(f"\n{dataset_name} SET: No data available")
            return 0.0
        
        print(f"\n{dataset_name} SET EVALUATION")
        print("-" * 40)
        
        correct = 0
        total = len(dataset)
        
        for item in dataset:
            embedding = item['embedding']
            true_person = item['person']
            true_category = item['category']
            
            pred_person, pred_category, distance = self.find_match(embedding)
            
            if pred_person == true_person and pred_category == true_category:
                correct += 1
        
        accuracy = (correct / total) * 100 if total > 0 else 0
        print(f"Overall Accuracy: {correct}/{total} = {accuracy:.2f}%")
        
        return accuracy
    
    def find_match(self, embedding, threshold=0.6):
        """Find the best match for a given embedding"""
        best_match = None
        best_category = None
        min_distance = float('inf')
        
        for category, persons in self.train_embeddings.items():
            for person_name, person_embedding in persons.items():
                distance = np.linalg.norm(embedding - person_embedding)
                
                if distance < min_distance:
                    min_distance = distance
                    best_match = person_name
                    best_category = category
        
        if min_distance < threshold:
            return best_match, best_category, min_distance
        else:
            return "Unknown", None, min_distance
    
    def save_model(self):
        """Save the updated model"""
        model_data = {
            'embeddings': self.train_embeddings,
            'val_data': self.val_data,
            'test_data': self.test_data,
            'train_ratio': self.train_ratio,
            'val_ratio': self.val_ratio,
            'test_ratio': self.test_ratio
        }
        
        with open(self.model_path, 'wb') as f:
            pickle.dump(model_data, f)
        print(f"\n✓ Model saved to {self.model_path}")
    
    def show_summary(self):
        """Show current model summary"""
        print("\n" + "="*60)
        print("CURRENT MODEL SUMMARY")
        print("="*60)
        
        total_persons = sum(len(persons) for persons in self.train_embeddings.values())
        print(f"Total persons: {total_persons}")
        
        for category, persons in self.train_embeddings.items():
            print(f"\n{category}: {len(persons)} persons")
            for person in persons.keys():
                # Count validation and test samples for this person
                val_count = sum(1 for d in self.val_data if d['person'] == person)
                test_count = sum(1 for d in self.test_data if d['person'] == person)
                print(f"  - {person} (val: {val_count}, test: {test_count})")
        
        print(f"\nTotal validation samples: {len(self.val_data)}")
        print(f"Total test samples: {len(self.test_data)}")

# Example usage functions
def interactive_mode():
    """Interactive mode for incremental training"""
    trainer = IncrementalFaceTrainer('inc_face_recognition_model.pkl')
    
    while True:
        print("\n" + "="*60)
        print("INCREMENTAL TRAINING MENU")
        print("="*60)
        print("1. Add new person")
        print("2. Add images to existing person")
        print("3. Remove person")
        print("4. Show model summary")
        print("5. Evaluate model")
        print("6. Save and exit")
        print("7. Exit without saving")
        
        choice = input("\nEnter choice (1-7): ").strip()
        
        if choice == '1':
            category = input("Enter category (Criminal/Familiar/Missing): ").strip()
            person_name = input("Enter person name: ").strip()
            folder = input("Enter folder path with images: ").strip()
            
            if trainer.add_new_person(category, person_name, folder):
                print("\n✅ Person added successfully!")
        
        elif choice == '2':
            category = input("Enter category (Criminal/Familiar/Missing): ").strip()
            person_name = input("Enter person name: ").strip()
            folder = input("Enter folder path with new images: ").strip()
            
            if trainer.add_images_to_existing_person(category, person_name, folder):
                print("\n✅ Images added successfully!")
        
        elif choice == '3':
            category = input("Enter category (Criminal/Familiar/Missing): ").strip()
            person_name = input("Enter person name: ").strip()
            
            if trainer.remove_person(category, person_name):
                print("\n✅ Person removed successfully!")
        
        elif choice == '4':
            trainer.show_summary()
        
        elif choice == '5':
            print("\nEvaluating model...")
            val_acc = trainer.evaluate(trainer.val_data, "VALIDATION")
            test_acc = trainer.evaluate(trainer.test_data, "TEST")
            print(f"\n📊 Validation Accuracy: {val_acc:.2f}%")
            print(f"📊 Test Accuracy: {test_acc:.2f}%")
        
        elif choice == '6':
            trainer.save_model()
            print("\n✅ Model saved. Exiting...")
            break
        
        elif choice == '7':
            print("\nExiting without saving...")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    print("="*60)
    print("INCREMENTAL FACE RECOGNITION TRAINER")
    print("="*60)
    print("\nThis tool allows you to:")
    print("✓ Add new persons without retraining entire dataset")
    print("✓ Add more images to existing persons")
    print("✓ Remove persons from the model")
    print("✓ Fast updates (only processes new data)")
    print("="*60)
    
    interactive_mode()