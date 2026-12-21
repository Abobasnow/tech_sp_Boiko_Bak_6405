import os
import grpc
from fastapi import APIRouter
from src.api.protos import recommendation_pb2, recommendation_pb2_grpc

GRPC_ADDR = f"{os.getenv('GRPC_HOST', 'grpc_service')}:{os.getenv('GRPC_PORT', '50051')}"

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("/{user_id}")
def get_recommendations(user_id: int):
    with grpc.insecure_channel(GRPC_ADDR) as channel:
        stub = recommendation_pb2_grpc.RecommendationServiceStub(channel)

        request = recommendation_pb2.RecommendationRequest(user_id=user_id)

        try:
            responses = stub.GetRecommendations(request, timeout=5.0)
            result = []
            for art in responses:
                result.append({
                    "id": art.id,
                    "title": art.title,
                    "tag": art.tag,
                })

            return {"user_id": user_id, "recommendations": result}

        except grpc.RpcError as e:
            return {"error": f"gRPC Error: {e.code()}", "details": e.details()}