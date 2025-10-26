import typer
from game import play

app = typer.Typer()

@app.command()
def main():
    play()
    
if __name__ == "__main__":
    app()