import grpc
from concurrent import futures
import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), "../../"))

# In production these would be generated from proto:
# import proto.user_pb2 as user_pb2
# import proto.user_pb2_grpc as user_pb2_grpc

from sqlalchemy.orm import Session
from services.user.database import SessionLocal, init_db, User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserServicer:
    """
    gRPC service implementation for user management.
    Handles GetUser, ValidateUser, and CreateUser RPCs.
    """

    def GetUser(self, request, context):
        db: Session = SessionLocal()
        try:
            user = db.query(User).filter(User.id == request.user_id).first()
            if not user:
                # Return empty response with found=False
                return {"found": False}
            return {
                "user_id": str(user.id),
                "username": user.username,
                "email": user.email,
                "role": user.role,
                "found": True,
            }
        finally:
            db.close()

    def ValidateUser(self, request, context):
        db: Session = SessionLocal()
        try:
            user = db.query(User).filter(User.username == request.username).first()
            if not user:
                return {"valid": False}
            if not pwd_context.verify(request.password, user.hashed_password):
                return {"valid": False}
            return {
                "valid": True,
                "user_id": str(user.id),
                "role": user.role,
            }
        finally:
            db.close()

    def CreateUser(self, request, context):
        db: Session = SessionLocal()
        try:
            existing = db.query(User).filter(User.username == request.username).first()
            if existing:
                return {"success": False, "message": "Username already taken"}
            user = User(
                username=request.username,
                email=request.email,
                hashed_password=request.hashed_password,
                role=request.role or "user",
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            return {
                "success": True,
                "user_id": str(user.id),
                "message": "User created successfully",
            }
        finally:
            db.close()


def serve():
    init_db()
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    # In production: user_pb2_grpc.add_UserServiceServicer_to_server(UserServicer(), server)
    server.add_insecure_port("[::]:50051")
    print("User gRPC service running on port 50051")
    server.start()
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
