"""Main CLI entry point for AI Agent."""

import click
from rich.console import Console
from rich.table import Table

from ..core.config import Config
from ..core.module_loader import ModuleLoader
from ..services.email_service import EmailService

console = Console()


@click.group()
@click.version_option(version="0.1.0")
@click.pass_context
def cli(ctx):
    """AI Agent - Multi-Purpose Personal Assistant.
    
    A modular system for managing reading, tasks, budgets, and more.
    """
    # Initialize configuration
    ctx.ensure_object(dict)
    ctx.obj['config'] = Config()
    ctx.obj['module_loader'] = ModuleLoader(ctx.obj['config'])


@cli.group()
@click.pass_context
def config(ctx):
    """Manage AI Agent configuration."""
    pass


@config.command('init')
@click.pass_context
def config_init(ctx):
    """Initialize configuration with interactive setup."""
    console.print("[bold blue]AI Agent Configuration Setup[/bold blue]\n")
    
    config_obj = ctx.obj['config']
    
    # Email configuration
    console.print("[yellow]Email Configuration[/yellow]")
    sender_email = click.prompt("Sender email (Gmail)", default=config_obj.get("email.sender_email", ""))
    receiver_email = click.prompt("Receiver email", default=config_obj.get("email.receiver_email", sender_email))
    
    config_obj.set("email.sender_email", sender_email)
    config_obj.set("email.receiver_email", receiver_email)
    
    console.print("\n[yellow]Note:[/yellow] Set GMAIL_APP_PASSWORD in .env file")
    console.print("Generate at: https://myaccount.google.com/apppasswords\n")
    
    # Module configuration
    console.print("[yellow]Module Configuration[/yellow]")
    
    modules = ["reading_tracker", "task_manager", "budget_tracker"]
    for module in modules:
        enabled = click.confirm(f"Enable {module}?", default=True)
        config_obj.set(f"modules.{module}.enabled", enabled)
    
    # Save configuration
    config_obj.save()
    console.print("\n[green]✓ Configuration saved![/green]")
    console.print(f"Config file: {config_obj.config_path}")


@config.command('show')
@click.pass_context
def config_show(ctx):
    """Show current configuration."""
    config_obj = ctx.obj['config']
    
    console.print("[bold blue]Current Configuration[/bold blue]\n")
    console.print(f"Config file: {config_obj.config_path}")
    console.print(f"Data directory: {config_obj.data_dir}")
    console.print(f"Logs directory: {config_obj.logs_dir}\n")
    
    # Email config
    console.print("[yellow]Email:[/yellow]")
    console.print(f"  Sender: {config_obj.get('email.sender_email', 'Not set')}")
    console.print(f"  Receiver: {config_obj.get('email.receiver_email', 'Not set')}")
    console.print(f"  SMTP: {config_obj.get('email.smtp_server')}:{config_obj.get('email.smtp_port')}\n")
    
    # Modules
    console.print("[yellow]Modules:[/yellow]")
    modules_config = config_obj.get("modules", {})
    for module_name, module_config in modules_config.items():
        enabled = module_config.get("enabled", False)
        status = "[green]enabled[/green]" if enabled else "[red]disabled[/red]"
        console.print(f"  {module_name}: {status}")


@cli.command()
@click.pass_context
def status(ctx):
    """Show status of all modules."""
    config_obj = ctx.obj['config']
    module_loader = ctx.obj['module_loader']
    
    # Load all modules
    module_loader.load_all_modules()
    
    # Create status table
    table = Table(title="AI Agent Status")
    table.add_column("Module", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Description")
    
    for name, module in module_loader.modules.items():
        status_info = module.get_status()
        status_str = "✓ Enabled" if status_info['enabled'] else "✗ Disabled"
        table.add_row(
            status_info['name'],
            status_str,
            status_info['description']
        )
    
    console.print(table)


@cli.group()
@click.pass_context
def email(ctx):
    """Email service commands."""
    pass


@email.command('test')
@click.pass_context
def email_test(ctx):
    """Test email configuration."""
    config_obj = ctx.obj['config']
    
    try:
        email_service = EmailService(config_obj)
        success = email_service.test_connection()
        
        if success:
            console.print("\n[green]✓ Email test successful![/green]")
        else:
            console.print("\n[red]✗ Email test failed. Check the error messages above.[/red]")
    
    except ValueError as e:
        console.print(f"[red]Configuration error: {e}[/red]")


# Dynamically add module commands
@cli.command(context_settings=dict(ignore_unknown_options=True))
@click.argument('module_name')
@click.argument('module_args', nargs=-1, type=click.UNPROCESSED)
@click.pass_context
def module(ctx, module_name, module_args):
    """Run a specific module command.
    
    Usage: ai-agent module <module_name> <command> [args]
    """
    config_obj = ctx.obj['config']
    module_loader = ctx.obj['module_loader']
    
    try:
        # Load the module
        mod = module_loader.load_module(module_name)
        
        if not mod.enabled:
            console.print(f"[yellow]Warning: Module '{module_name}' is disabled[/yellow]")
            if not click.confirm("Continue anyway?"):
                return
        
        # Get module CLI commands
        module_cli = mod.get_cli_commands()
        
        # Invoke the module CLI with remaining arguments
        module_cli.main(args=module_args, standalone_mode=False)
    
    except KeyError:
        console.print(f"[red]Module '{module_name}' not found[/red]")
        console.print("\nAvailable modules:")
        for name in module_loader.discover_modules():
            console.print(f"  - {name}")
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")


if __name__ == '__main__':
    cli()

