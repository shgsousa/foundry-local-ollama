import click
import os
import threading
import time
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeRemainingColumn
from openai import OpenAI

from foundry_local_ollama.utils.server import get_foundry_manager, get_model_info_sdk, get_all_models_sdk, format_size_mb

console = Console()

def get_client():
    host = os.getenv('OLLAMA_HOST', 'http://localhost:11545')
    return OpenAI(api_key='ollama', base_url=host)

@click.group()
def cli():
    """flollama CLI - an Ollama-compatible interface for Foundry Local"""
    pass

@cli.command(name='serve')
@click.option('--host', default='localhost', help='Host to bind to')
@click.option('--port', default=11545, help='Port to bind to')
def serve(host, port):
    """Start the Foundry Local Ollama server"""
    from foundry_local_ollama.__main__ import main as start_server
    console.print(f'[green]Starting server on {host}:{port}...[/green]')
    start_server()

@cli.command(name='run')
@click.argument('model')
@click.argument('prompt', required=False)
@click.option('--format', type=click.Choice(['json']), help='Response format')
@click.option('--keepalive', help='Duration to keep model loaded')
@click.option('--verbose', is_flag=True, help='Show timing information')
@click.option('--nowordwrap', is_flag=True, help='Don''t wordwrap')
def run(model, prompt, format, keepalive, verbose, nowordwrap):
    """Chat with a model"""
    client = get_client()
    if prompt:
        # Single shot mode
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            stream=True
        )
        for chunk in response:
            content = chunk.choices[0].delta.content or ''
            console.print(content, end='', highlight=False)
        console.print()
    else:
        # Interactive mode
        console.print(f'[bold blue]Chat with {model}[/bold blue]')
        console.print('Type your message and press Enter. Use /bye to exit.')
        
@cli.command(name='list')  # Updated name from 'flollama list' suggestion
def list_models():
    """List all available models from Foundry Local"""
    manager = get_foundry_manager()
    models = get_all_models_sdk()

    table = Table(title="Available Models")
    table.add_column("NAME")
    table.add_column("ID")
    table.add_column("SIZE")
    table.add_column("CACHED")
    table.add_column("MODIFIED")
    
    # Sort: cached models first, then by name
    models = sorted(models, key=lambda m: (not m.get('is_cached', False), m.get('alias', '')))
    
    for m in models:
        is_cached = m.get('is_cached', False)
        cached_str = "[green]✓[/green]" if is_cached else "[red]✗[/red]"
        
        # Format date as yyyy-mm-dd
        created_at = m.get('created_at')
        if created_at:
            from datetime import datetime
            try:
                date_str = datetime.fromtimestamp(created_at).strftime('%Y-%m-%d')
            except:
                date_str = 'N/A'
        else:
            date_str = 'N/A'
        
        table.add_row(
            m.get('alias'),
            m.get('id'),
            format_size_mb(m.get('file_size_mb')),
            cached_str,
            date_str
        )

    console.print(table)

@cli.command(name='ps')
def ps():
    """List currently running models"""
    console.print('[yellow]Foundry Local Ollama is stateless; models are loaded on-demand.[/yellow]')

@cli.command(name='show')
@click.argument('model')
@click.option('--verbose', '-v', is_flag=True)
@click.option('--parameters', is_flag=True)
@click.option('--license', is_flag=True)
@click.option('--modelfile', is_flag=True)
@click.option('--system', is_flag=True)
def show(model, verbose, parameters, license, modelfile, system):
    """Show detailed information about a model"""
    info = get_model_info_sdk(model)
    if info:
        if verbose:
            console.print_json(data=info)
        else:
            console.print(f'[bold]Model:[/bold] {info.get("alias")}')
            console.print(f'[bold]ID:[/bold] {info.get("id")}')
            console.print(f'[bold]Size:[/bold] {format_size_mb(info.get("file_size_mb"))}')
            console.print(f'[bold]Type:[/bold] {info.get("model_type")}')
            console.print(f'[bold]Device:[/bold] {info.get("device")}')
            console.print(f'[bold]Cached:[/bold] {info.get("is_cached")}')
            console.print(f'[bold]Loaded:[/bold] {info.get("is_loaded")}')
    else:
        console.print(f'[red]Model "{model}" not found.')

@cli.command(name='pull')
@click.argument('model')
def pull(model):
    """Pull (download) a model from Foundry Local"""
    import signal
    import subprocess
    from rich.progress import Progress, BarColumn, TextColumn

    console.print(f'[cyan]Downloading model {model}...[/cyan]')
    console.print('[yellow]Press Ctrl+C to cancel[/yellow]')

    # Set up progress bar
    progress = Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("{task.completed}/{task.total}")
    )

    def run_foundry_download():
        """Run the foundry model download with streaming output"""
        process = subprocess.Popen(
            ["foundry", "model", "download", model],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,  # Line buffered
            universal_newlines=True
        )

        try:
            for line in process.stdout:
                if process.poll() is None:  # Only print if process is still running
                    progress.update(
                                            "downloading",
                                            description=f"Downloading {model}: {line.strip()}"
                                        )
                else:
                    break

            return_code = process.wait()
            if return_code != 0:
                raise subprocess.CalledProcessError(return_code, ["foundry", "model", "download", model])

        except KeyboardInterrupt:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            console.print("\n[yellow]Download cancelled by user.[/yellow]")
            raise SystemExit(1)

    # Install signal handler for cancellation
    def cancel_handler(sig, frame):
        console.print("\n[red]Cancelling download...[/red]")
        progress.stop()
        raise SystemExit(1)

    try:
        old_handler = signal.signal(signal.SIGINT, cancel_handler)
        run_foundry_download()
        console.print("[green]✓ Model downloaded successfully![/green]")

    except subprocess.CalledProcessError as e:
        console.print(f"[red]Error downloading model: {e.stderr or 'Unknown error'}[/red]")
    finally:
        signal.signal(signal.SIGINT, old_handler)

# Create the cancelled flag in global scope if not already set
if 'cancelled' not in globals():
    globals()['cancelled'] = False

@cli.command(name='stop')
@click.argument('model')
def stop(model):
    """Informational command about stopping models"""
    console.print(f'[info] Models in Foundry Local are auto-unloaded when idle.')

if __name__ == '__main__':
    cli()

