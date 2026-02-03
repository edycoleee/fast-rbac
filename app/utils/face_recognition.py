"""Face recognition utilities using DeepFace"""
import base64
import numpy as np
from io import BytesIO
from PIL import Image
import logging
from typing import Optional
import pickle
from sqlalchemy.orm import Session

try:
    from deepface import DeepFace
    DEEPFACE_AVAILABLE = True
except ImportError:
    DEEPFACE_AVAILABLE = False
    logging.warning("DeepFace not installed. Face recognition features will be disabled.")

logger = logging.getLogger(__name__)

# Face recognition model configuration
MODEL_NAME = "Facenet512"  # Can be: VGGFace, Facenet, OpenFace, DeepFace, ArcFace, etc.
THRESHOLD = 0.3  # Distance threshold for face matching


def extract_embedding(image_base64: str, model: str = MODEL_NAME) -> Optional[np.ndarray]:
    """
    Extract face embedding from base64 encoded image
    
    Args:
        image_base64: Base64 encoded image string
        model: Face recognition model to use
        
    Returns:
        Face embedding as numpy array or None if no face found
    """
    if not DEEPFACE_AVAILABLE:
        logger.error("DeepFace is not installed")
        return None
    
    try:
        # Decode base64 image
        image_data = base64.b64decode(image_base64)
        image = Image.open(BytesIO(image_data))
        
        # Convert PIL Image to numpy array
        img_array = np.array(image)
        
        # Extract embedding using DeepFace
        embedding_objs = DeepFace.represent(
            img_path=img_array,
            model_name=model,
            enforce_detection=True  # Require face detection
        )
        
        if embedding_objs and len(embedding_objs) > 0:
            embedding = np.array(embedding_objs[0]["embedding"])
            logger.info(f"Face embedding extracted successfully. Shape: {embedding.shape}")
            return embedding
        else:
            logger.warning("No face detected in image")
            return None
            
    except Exception as e:
        logger.error(f"Error extracting embedding: {str(e)}")
        return None


def match_face_embedding(
    embedding: np.ndarray,
    db: Session,
    threshold: float = THRESHOLD,
    model: str = MODEL_NAME
):
    """
    Match face embedding against database of employees
    
    Args:
        embedding: Face embedding to match
        db: Database session
        threshold: Distance threshold for matching
        model: Face recognition model used
        
    Returns:
        Matching Pegawai object or None
    """
    if not DEEPFACE_AVAILABLE:
        logger.error("DeepFace is not installed")
        return None
    
    try:
        from app.models.pegawai import Pegawai
        
        # Query all pegawai with face embeddings
        pegawai_list = db.query(Pegawai).filter(
            Pegawai.face_embedding.isnot(None),
            Pegawai.is_active == True
        ).all()
        
        best_match = None
        best_distance = float('inf')
        
        for pegawai in pegawai_list:
            try:
                # Deserialize stored embedding
                stored_embedding = pickle.loads(pegawai.face_embedding)
                
                # Calculate Euclidean distance
                distance = DeepFace.verify(
                    img1_path=embedding,
                    img2_path=stored_embedding,
                    model_name=model,
                    enforce_detection=False,
                    distance_metric="euclidean"
                )
                
                # Calculate distance manually if needed
                dist = np.linalg.norm(embedding - stored_embedding)
                
                if dist < best_distance:
                    best_distance = dist
                    best_match = pegawai
                    
            except Exception as e:
                logger.warning(f"Error matching face for pegawai {pegawai.id_pegawai}: {str(e)}")
                continue
        
        # Return match only if distance is below threshold
        if best_distance <= threshold:
            logger.info(f"Face matched to pegawai {best_match.id_pegawai} with distance {best_distance:.4f}")
            return best_match
        else:
            logger.info(f"No face matched. Best distance: {best_distance:.4f} > threshold: {threshold}")
            return None
            
    except Exception as e:
        logger.error(f"Error matching face: {str(e)}")
        return None


def store_face_embedding(
    image_base64: str,
    pegawai_id: int,
    db: Session,
    model: str = MODEL_NAME
) -> bool:
    """
    Extract and store face embedding for pegawai
    
    Args:
        image_base64: Base64 encoded image
        pegawai_id: Pegawai ID
        db: Database session
        model: Face recognition model to use
        
    Returns:
        True if successful, False otherwise
    """
    try:
        from app.models.pegawai import Pegawai
        
        # Extract embedding
        embedding = extract_embedding(image_base64, model)
        if embedding is None:
            return False
        
        # Get pegawai
        pegawai = db.query(Pegawai).filter(Pegawai.id_pegawai == pegawai_id).first()
        if not pegawai:
            logger.warning(f"Pegawai {pegawai_id} not found")
            return False
        
        # Store embedding as binary
        pegawai.face_embedding = pickle.dumps(embedding)
        pegawai.face_encoding_version = "deepface_v1"
        
        db.commit()
        logger.info(f"Face embedding stored for pegawai {pegawai_id}")
        return True
        
    except Exception as e:
        logger.error(f"Error storing embedding: {str(e)}")
        db.rollback()
        return False


def update_face_threshold(new_threshold: float) -> None:
    """Update global face matching threshold"""
    global THRESHOLD
    THRESHOLD = new_threshold
    logger.info(f"Face threshold updated to {new_threshold}")


def get_face_stats(embedding: np.ndarray) -> dict:
    """
    Get statistics about an embedding
    
    Args:
        embedding: Face embedding
        
    Returns:
        Statistics dictionary
    """
    return {
        "embedding_dimension": embedding.shape[0] if hasattr(embedding, 'shape') else len(embedding),
        "min_value": float(np.min(embedding)),
        "max_value": float(np.max(embedding)),
        "mean_value": float(np.mean(embedding)),
        "std_value": float(np.std(embedding))
    }
