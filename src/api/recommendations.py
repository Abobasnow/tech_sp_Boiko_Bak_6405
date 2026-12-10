import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '../../grpc_service'))

import grpc
from fastapi import APIRouter
from protos import recommendation_pb2, recommendation_pb2_grpc

router = APIRouter(prefix="/recommendations", tags=["Recommendations"])


@router.get("/{user_id}")
def get_recommendations(user_id: int):
    with grpc.insecure_channel('grpc_service:50051') as channel:
        stub = recommendation_pb2_grpc.RecommendationServiceStub(channel)

        request = recommendation_pb2.RecommendationRequest(user_id=user_id)

        try:
            responses = stub.GetRecommendations(request)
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