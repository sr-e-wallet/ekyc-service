"""
Example usage of eKYC service API.
Demonstrates how to use the service for complete verification.
"""
import requests
import json
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000"
API_V1 = f"{BASE_URL}/api/v1"


def create_user():
    """Example: Create a user (in production, use proper user registration)."""
    # For this example, assume user already exists
    # In real scenario, you'd call a user creation endpoint
    user_id = "123e4567-e89b-12d3-a456-426614174000"
    return user_id


def upload_document(user_id: str, front_image_path: str, back_image_path: str = None):
    """
    Example: Upload document for verification.
    
    Args:
        user_id: User identifier
        front_image_path: Path to front image
        back_image_path: Optional path to back image
        
    Returns:
        Document upload response
    """
    url = f"{API_V1}/documents/upload"
    
    files = {
        'front_image': open(front_image_path, 'rb')
    }
    
    if back_image_path:
        files['back_image'] = open(back_image_path, 'rb')
    
    data = {
        'user_id': user_id,
        'document_type': 'cccd'
    }
    
    response = requests.post(url, data=data, files=files)
    
    # Close files
    for f in files.values():
        f.close()
    
    return response.json()


def verify_document(document_id: str):
    """
    Example: Verify document using OCR.
    
    Args:
        document_id: Document identifier
        
    Returns:
        Verification result
    """
    url = f"{API_V1}/documents/verify"
    
    payload = {
        "document_id": document_id
    }
    
    response = requests.post(url, json=payload)
    return response.json()


def verify_face(user_id: str, document_id: str, selfie_path: str):
    """
    Example: Verify face against document.
    
    Args:
        user_id: User identifier
        document_id: Document identifier
        selfie_path: Path to selfie image
        
    Returns:
        Face verification result
    """
    url = f"{API_V1}/faces/verify"
    
    files = {
        'selfie': open(selfie_path, 'rb')
    }
    
    data = {
        'user_id': user_id,
        'document_id': document_id
    }
    
    response = requests.post(url, data=data, files=files)
    
    # Close file
    files['selfie'].close()
    
    return response.json()


def check_liveness(video_path: str):
    """
    Example: Check liveness from video.
    
    Args:
        video_path: Path to video file
        
    Returns:
        Liveness check result
    """
    url = f"{API_V1}/faces/liveness/check"
    
    files = {
        'video': open(video_path, 'rb')
    }
    
    response = requests.post(url, files=files)
    
    # Close file
    files['video'].close()
    
    return response.json()


def complete_verification_flow(user_id: str):
    """
    Example: Complete eKYC verification flow.
    
    Args:
        user_id: User identifier
        
    Returns:
        Final verification result
    """
    # 1. Start verification
    url = f"{API_V1}/verification/start"
    payload = {
        "user_id": user_id,
        "document_type": "cccd"
    }
    
    response = requests.post(url, json=payload)
    verification = response.json()
    session_id = verification['session_id']
    
    print(f"Verification started: {session_id}")
    
    # 2. Upload and verify document
    # (Use actual image paths)
    # doc_result = upload_document(user_id, "path/to/front.jpg", "path/to/back.jpg")
    # verify_result = verify_document(doc_result['document_id'])
    
    # 3. Verify face
    # face_result = verify_face(user_id, doc_result['document_id'], "path/to/selfie.jpg")
    
    # 4. Check liveness
    # liveness_result = check_liveness("path/to/video.mp4")
    
    # 5. Complete verification
    url = f"{API_V1}/verification/complete"
    payload = {
        "session_id": session_id,
        "final_check": True
    }
    
    response = requests.post(url, json=payload)
    final_result = response.json()
    
    print(f"Verification completed: {final_result['status']}")
    print(f"User verified: {final_result['user_verified']}")
    print(f"Overall score: {final_result['overall_score']}")
    
    return final_result


def check_verification_status(session_id: str):
    """
    Example: Check verification status.
    
    Args:
        session_id: Session identifier
        
    Returns:
        Verification status
    """
    url = f"{API_V1}/verification/status/{session_id}"
    
    response = requests.get(url)
    return response.json()


def main():
    """Run examples."""
    print("eKYC Service API Examples")
    print("=" * 50)
    
    # Check health
    response = requests.get(f"{BASE_URL}/health")
    print(f"\nHealth Check: {response.json()}")
    
    # Example user ID (replace with actual user ID)
    user_id = "123e4567-e89b-12d3-a456-426614174000"
    
    print(f"\nUser ID: {user_id}")
    
    # Note: Replace with actual file paths to run examples
    print("\nTo run complete examples, replace paths with actual files:")
    print("- front_image_path: Path to document front image")
    print("- back_image_path: Path to document back image")
    print("- selfie_path: Path to selfie image")
    print("- video_path: Path to liveness video")
    
    # Uncomment and use with actual files:
    # result = complete_verification_flow(user_id)
    # print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
