import gradio as gr

from helpers import config
from helpers.config import ALL_GENRES
from controllers.MovieController import MovieController

movie_controller = MovieController()

genre = ["All"] + ALL_GENRES


def recommend_movies(
    query: str,
    genre: str = None,
):
    return movie_controller.recommend_movies(query, genre)


with gr.Blocks(theme=gr.themes.Glass()) as dashboard:
    gr.HTML("<h1 style='text-align:center; font-size:48px; margin-top:10px;'>🍿 BotCorn</h1>")

    with gr.Row():
        user_query = gr.Textbox(
            label="Please enter a description of a movie:",
            placeholder="e.g. A movie about war")
        category_dropdown = gr.Dropdown(
            choices=genre,
            value="All",
            label="Select a category:"
        )

        submit_button = gr.Button("Find recommendations")

    gr.Markdown("## Recommendations")
    output = gr.Gallery(
        label="Recommended Movies",
        columns=8,
        rows=3
    )

    submit_button.click(
        fn=recommend_movies,
        inputs=[user_query, category_dropdown],
        outputs=output
    )
