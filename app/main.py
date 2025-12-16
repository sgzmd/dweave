import typer
from pathlib import Path
from typing import List, Optional
from app.core.processor import ProcessorPipeline
from app.core.fb2 import process_fb2
from app.processors.registry import ProcessorRegistry

app = typer.Typer()


@app.command()
def process(
    input_file: Path = typer.Argument(
        ..., exists=True, dir_okay=False, help="Path to the source FB2 file."
    ),
    output: Optional[Path] = typer.Option(
        None, "--output", "-o", help="Save the processed file to a specific path."
    ),
    no_output: bool = typer.Option(
        False, "--no-output", help="Run processors but do not save the file."
    ),
    processors: List[str] = typer.Option(
        ...,
        "--processor",
        "-p",
        help="Name of processor to use. Can be used multiple times.",
    ),
):
    """
    Process FB2 file using selected processors.
    """
    # Validate mutually exclusive flags
    if output and no_output:
        typer.echo("Error: --output and --no-output are mutually exclusive.", err=True)
        raise typer.Exit(code=1)

    # Validate processors
    if not processors:
        typer.echo(
            "Error: No processors to run. Please specify at least one processor with --processor / -p.",
            err=True,
        )
        raise typer.Exit(code=1)

    # Determine validation logic
    output_path = None
    if not no_output:
        if output:
            output_path = output
        else:
            # Default behavior
            output_path = input_file.with_name(
                f"{input_file.stem}_processed{input_file.suffix}"
            )

    # Build Pipeline
    pipeline = ProcessorPipeline()
    try:
        for proc_str in processors:
            # Parse format: name:k=v,k2=v2
            if ":" in proc_str:
                name, args_str = proc_str.split(":", 1)
                kwargs = {}
                if args_str:
                    for arg in args_str.split(","):
                        if "=" in arg:
                            key, val = arg.split("=", 1)
                            kwargs[key] = val
                        else:
                            # Handle flag-like args if needed, or error
                            pass
            else:
                name = proc_str
                kwargs = {}

            processor = ProcessorRegistry.get_processor(name, **kwargs)
            pipeline.add_processor(processor)
    except Exception as e:
        typer.echo(f"Error initializing processors: {e}", err=True)
        raise typer.Exit(code=1)

    # Run processing
    typer.echo(
        f"Processing {input_file} with processors: {', '.join(processors)}...", err=True
    )
    try:
        process_fb2(input_file, output_path, pipeline)

        # Call finish on pipeline
        pipeline.finish()

        if output_path:
            typer.echo(f"Successfully saved to {output_path}", err=True)
        else:
            typer.echo("Processing complete (no output saved).", err=True)
    except Exception as e:
        typer.echo(f"Error processing file: {e}", err=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
