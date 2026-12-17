import gradio as gr

from routes.dashboard import dashboard


if __name__ == "__main__":
    dashboard.launch(theme=gr.themes.Glass())
