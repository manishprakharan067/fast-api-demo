from fastapi import Depends, FastAPI, HTTPException, Response, status
from pydantic import BaseModel
import psycopg

app = FastAPI()


# while True:
#     try:
#         with psycopg.connect(
#             "postgresql://manishprakharan:postgres@localhost:5432/fastapi"
#         ) as conn:
#             with conn.cursor() as cur:
#                 cursor = cur
#                 break
#     except psycopg.Error as e:
#         print(f"Database Error: {e}")
#     except Exception as e:
#         print(f"Unexpected error: {e}")


def get_db():
    conn = psycopg.connect(
        "postgresql://manishprakharan:postgres@localhost:5432/fastapi2"
    )
    try:
        yield conn
    finally:
        conn.close()


class Post(BaseModel):
    title: str
    content: str
    published: bool = True
    # rating: Optional[int] = None


my_posts = [
    {"title": "title2", "content": "content2", "id": 1},
    {"title": "title3", "content": "content3", "id": 2},
]


@app.get("/")
async def root():
    return {"Message": "Hello World"}


@app.get("/posts")
def get_posts(conn=Depends(get_db)):
    with conn.cursor() as cur:
        cur.execute("SELECT * FROM posts")
        posts = cur.fetchall()

    return {"data": posts}


# @app.post("/createposts")
# def create_posts(payLoad: dict = Body(...)):
#     print(payLoad)
#     return {"data": f"{payLoad['title']} {payLoad['content']}"}


@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_posts(post: Post, conn=Depends(get_db)):
    # post_dict = post.model_dump()
    with conn.cursor() as cur:
        cur.execute(
            "insert into posts (title, content, published) values (%s, %s, %s) RETURNING *",
            (post.title, post.content, post.published),
        )
        conn.commit()
        new_post = cur.fetchone()

    # post_dict["id"] = randrange(0, 1000000)
    # my_posts.append(post_dict)
    return {"data": f"{new_post}"}


@app.get("/posts/latest")
def get_latest_posts():
    post = my_posts[len(my_posts) - 1]
    return {"data": post}


@app.get("/posts/{id}")
def get_post(id: int, response: Response, conn=Depends(get_db)):
    print(id)
    # for post in my_posts:
    #     if post["id"] == id:
    #         return post
    with conn.cursor() as cur:
        cur.execute("select * from posts where id = %s", (id,))

        post = cur.fetchone()
        return {"Fetch By Id": post}
    # response.status_code = status.HTTP_404_NOT_FOUND
    # return "No Post Found"
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No Post Found")


@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_posts(id: int, conn=Depends(get_db)):
    # post_to_remove = next(filter(lambda post: post["id"] == id, my_posts), None)
    with conn.cursor() as cur:
        cur.execute("delete from posts where id = %s returning *", (id,))
        conn.commit()
    # if not post_to_remove:
    #     raise HTTPException(
    #         status_code=status.HTTP_404_NOT_FOUND,
    #         detail=f"Post with id {id} was not found",
    #     )
    # my_posts.remove(post_to_remove)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/posts/{id}")
def update_posts(id: int, post: Post, conn=Depends(get_db)):
    # post_to_update = next(filter(lambda post: post["id"] == id, my_posts), None)

    with conn.cursor() as cur:
        cur.execute(
            "update posts set title=%s, content=%s, published=%s where id=%s returning *",
            (post.title, post.content, post.published, id),
        )
        conn.commit()
        post_to_update = cur.fetchone()
    if not post_to_update:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Post with id {id} was not found",
        )
    # post_to_update["title"] = post.title
    # post_to_update["content"] = post.content
    return {"Updated COntent": post_to_update}
