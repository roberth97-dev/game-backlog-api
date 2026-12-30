import db.models.user
def game_schema(game) -> dict:
    return{
        "id": str(game["_id"]),
        "title": game["title"],
        "platform": game["platform"],
        "status": game["status"],
        "rating": game["rating"],
        "user_id": str(game["user_id"])
    }

def games_schema(games) -> list:
    return [game_schema(game) for game in games]