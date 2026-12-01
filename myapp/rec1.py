import os
import torch
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from facenet_pytorch import MTCNN, InceptionResnetV1
import pickle
import cv2

class FaceRecognitionDetector:
    def __init__(self, model_path='inc_face_recognition_model.pkl', threshold=0.6):
        """
        Initialize the face recognition detector
        
        Args:
            model_path: Path to the saved model file
            threshold: Distance threshold for face matching (lower = stricter)
        """
        self.model_path = model_path
        self.threshold = threshold
        
        # Initialize MTCNN and InceptionResnetV1
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.mtcnn = MTCNN(
            image_size=160,
            margin=0,
            min_face_size=20,
            thresholds=[0.6, 0.7, 0.7],
            factor=0.709,
            post_process=True,
            device=self.device,
            keep_all=True  # Detect multiple faces
        )
        
        self.resnet = InceptionResnetV1(pretrained='vggface2').eval().to(self.device)
        
        # Load the trained model
        self.load_model()
    
    def load_model(self):
        """Load the embeddings database"""
        try:
            with open(self.model_path, 'rb') as f:
                model_data = pickle.load(f)
            
            # Handle both old and new format
            if isinstance(model_data, dict) and 'embeddings' in model_data:
                self.embeddings_db = model_data['embeddings']
                print(f"✓ Model loaded from {self.model_path}")
                print(f"  Training split: {model_data.get('train_ratio', 'N/A')*100:.0f}% train, "
                      f"{model_data.get('val_ratio', 'N/A')*100:.0f}% val, "
                      f"{model_data.get('test_ratio', 'N/A')*100:.0f}% test")
            else:
                # Old format (backward compatibility)
                self.embeddings_db = model_data
                print(f"✓ Model loaded from {self.model_path} (legacy format)")
            
            # Print loaded categories
            for category, persons in self.embeddings_db.items():
                print(f"  {category}: {len(persons)} persons")
        except FileNotFoundError:
            print(f"Error: Model file '{self.model_path}' not found!")
            print("Please run the training script first.")
            exit(1)
    
    def extract_face_embedding(self, face_tensor):
        """Extract embedding from a face tensor"""
        with torch.no_grad():
            face_tensor = face_tensor.to(self.device)
            embedding = self.resnet(face_tensor).cpu().numpy()
        return embedding
    
    def find_match(self, embedding):
        """Find the best match for a given embedding"""
        best_match = None
        best_category = None
        min_distance = float('inf')
        
        for category, persons in self.embeddings_db.items():
            for person_name, person_embedding in persons.items():
                # Calculate Euclidean distance
                distance = np.linalg.norm(embedding - person_embedding)
                
                if distance < min_distance:
                    min_distance = distance
                    best_match = person_name
                    best_category = category
        
        # Only return match if distance is below threshold
        if min_distance < self.threshold:
            return best_match, best_category, min_distance
        else:
            return "Unknown", None, min_distance
    
    def detect_faces(self, image_path, output_path=None):
        """Detect and recognize faces in an image"""
        # Load image
        img = Image.open(image_path).convert('RGB')
        img_draw = img.copy()
        draw = ImageDraw.Draw(img_draw)
        
        # Detect faces and get bounding boxes
        boxes, probs = self.mtcnn.detect(img)
        
        if boxes is None:
            print("No faces detected in the image")
            return img_draw, []
        
        # Get face tensors
        faces = self.mtcnn(img)
        
        if faces is None:
            print("Could not extract face features")
            return img_draw, []
        
        # Handle single face case
        if faces.dim() == 3:
            faces = faces.unsqueeze(0)
        
        results = []
        
        # Process each detected face
        for i, (box, face) in enumerate(zip(boxes, faces)):
            # Extract embedding
            embedding = self.extract_face_embedding(face.unsqueeze(0))[0]
            
            # Find match
            name, category, distance = self.find_match(embedding)
            
            # Draw bounding box
            box = box.astype(int)
            x1, y1, x2, y2 = box
            
            # Color based on category
            color_map = {
                'Criminal': (255, 0, 0),      # Red
                'Missing': (255, 165, 0),     # Orange
                'Familiar': (0, 255, 0),      # Green
                None: (128, 128, 128)         # Gray for unknown
            }
            color = color_map.get(category, (128, 128, 128))
            
            # Draw rectangle
            draw.rectangle([x1, y1, x2, y2], outline=color, width=3)
            
            # Prepare label
            if category:
                label = f"{category}: {name}"
            else:
                label = name
            label += f" ({distance:.2f})"
            
            # Draw label background
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            # Get text size
            bbox = draw.textbbox((x1, y1), label, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            # Draw background rectangle for text
            draw.rectangle(
                [x1, y1 - text_height - 10, x1 + text_width + 10, y1],
                fill=color
            )
            
            # Draw text
            draw.text((x1 + 5, y1 - text_height - 5), label, fill=(255, 255, 255), font=font)
            
            results.append({
                'name': name,
                'category': category,
                'distance': distance,
                'box': box.tolist(),
                'confidence': float(probs[i])
            })
            
            print(f"Face {i+1}: {label} (confidence: {probs[i]:.3f})")
        
        # Save output image if path provided
        if output_path:
            img_draw.save(output_path)
            print(f"\n✓ Output saved to {output_path}")
        
        return img_draw, results
    
    def detect_from_webcam(self):
        """Real-time face detection from webcam"""
        cap = cv2.VideoCapture(0)
        
        print("Starting webcam... Press 'q' to quit")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(rgb_frame)
            
            # Detect faces
            boxes, probs = self.mtcnn.detect(img_pil)
            
            if boxes is not None:
                faces = self.mtcnn(img_pil)
                
                if faces is not None:
                    if faces.dim() == 3:
                        faces = faces.unsqueeze(0)
                    
                    for box, face in zip(boxes, faces):
                        # Extract embedding and find match
                        embedding = self.extract_face_embedding(face.unsqueeze(0))[0]
                        name, category, distance = self.find_match(embedding)
                        
                        # Draw on frame
                        box = box.astype(int)
                        x1, y1, x2, y2 = box
                        
                        color_map = {
                            'Criminal': (0, 0, 255),
                            'Missing': (0, 165, 255),
                            'Familiar': (0, 255, 0),
                            None: (128, 128, 128)
                        }
                        color = color_map.get(category, (128, 128, 128))
                        
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                        
                        label = f"{category}: {name}" if category else name
                        label += f" ({distance:.2f})"
                        
                        cv2.putText(frame, label, (x1, y1 - 10),
                                  cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            cv2.imshow('Face Recognition', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    # Initialize detector
    detector = FaceRecognitionDetector(
        model_path='inc_face_recognition_model.pkl',
        threshold=0.6  # Adjust this value (0.4-0.8 recommended)
    )
    
    # Example 1: Detect faces in an image
    print("\n=== Image Detection ===")
    test_image = input("Enter image path (or press Enter to skip): ").strip()
    
    if test_image and os.path.exists(test_image):
        output_path = "output_" + os.path.basename(test_image)
        img_result, results = detector.detect_faces(test_image, output_path)
        
        print("\n=== Detection Results ===")
        for i, result in enumerate(results, 1):
            print(f"Face {i}:")
            print(f"  Name: {result['name']}")
            print(f"  Category: {result['category']}")
            print(f"  Distance: {result['distance']:.3f}")
            print(f"  Confidence: {result['confidence']:.3f}")
    
    # Example 2: Real-time webcam detection
    print("\n=== Webcam Detection ===")
    use_webcam = input("Start webcam detection? (y/n): ").strip().lower()
    
    if use_webcam == 'y':
        detector.detect_from_webcam()