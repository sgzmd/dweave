import typer
from pathlib import Path
from typing import Optional
from app.core.processor import ProcessorPipeline
from app.processors.noun_capitalizer import NounCapitalizer
from app.core.fb2 import process_fb2

app = typer.Typer()

@app.command()
def process(
    input_file: Path = typer.Argument(..., exists=True, dir_okay=False, help="Path to the source FB2 file."),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Save the processed file to a specific path."),
    no_output: bool = typer.Option(False, "--no-output", help="Run processors but do not save the file."),
):
    """
    Process FB2 file using NounCapitalizer.
    """
    # Validate mutually exclusive flags
    if output and no_output:
        typer.echo("Error: --output and --no-output are mutually exclusive.", err=True)
        raise typer.Exit(code=1)

    # Determine validation logic
    output_path = None
    if not no_output:
        if output:
            output_path = output
        else:
            # Default behavior
            output_path = input_file.with_name(f"{input_file.stem}_processed{input_file.suffix}")

    # Build Pipeline
    pipeline = ProcessorPipeline()
    try:
        pipeline.add_processor(NounCapitalizer())
    except Exception as e:
        typer.echo(f"Error initializing processors: {e}", err=True)
        raise typer.Exit(code=1)

    # Run processing
    typer.echo(f"Processing {input_file}...")
    try:
        process_fb2(input_file, output_path, pipeline)
        if output_path:
            typer.echo(f"Successfully saved to {output_path}")
        else:
            typer.echo("Processing complete (no output saved).")
    except Exception as e:
        typer.echo(f"Error processing file: {e}", err=True)
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
