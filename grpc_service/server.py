import grpc
import os
from concurrent import futures
from protos import recommendation_pb2
from protos import recommendation_pb2_grpc


class RecommendationServicer(recommendation_pb2_grpc.RecommendationServiceServicer):

    def GetRecommendations(self, request, context):
        print(f"[gRPC] Получен stream-запрос для пользователя {request.user_id}", flush=True)
        if request.user_id == 1:
            articles = [
                {"id": 1, "title": "Новости СНО", "tag": "Новости"},
                {"id": 2, "title": "Мемы", "tag": "Юмор"},
            ]
        else:
            articles = [
                {"id": 3, "title": "Анонс квиза", "tag": "Анонсы"},
            ]

        for a in articles:
            yield recommendation_pb2.Article(
                id=a["id"],
                title=a["title"],
                tag=a["tag"],
            )


def serve():
    port = os.getenv("GRPC_PORT", "50051")
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    recommendation_pb2_grpc.add_RecommendationServiceServicer_to_server(
        RecommendationServicer(), server
    )
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"gRPC Server started on port {port}", flush=True)
    server.wait_for_termination()


if __name__ == '__main__':
    serve()