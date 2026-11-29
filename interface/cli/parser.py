"""Click-based CLI parser for EXE Loader."""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in (ROOT, os.path.join(ROOT, "core", "python"), os.path.join(ROOT, "interface")):
    if p not in sys.path:
        sys.path.insert(0, p)

import click

from interface.cli.commands import build_context

VERSION = "0.1.0"


def _ctx():
    return click.get_current_context().obj


@click.group()
@click.version_option(VERSION, prog_name="exe-loader")
@click.pass_context
def cli(ctx):
    """EXE Loader - manage Windows applications on Ubuntu/Debian via Wine."""
    if os.geteuid() == 0 and os.environ.get("EXELOADER_ALLOW_ROOT") != "1":
        raise click.ClickException("Refusing to run as root. Run as a normal user.")
    ctx.obj = build_context()


@cli.command()
@click.option("--prefix", default=None, help="Prefix to inspect for Wine DPI")
def doctor(prefix):
    """Check system, Wine, display, and native core status."""
    c = _ctx()
    native = c["native"]
    click.echo(f"EXE Loader {VERSION}")
    click.echo(f"OS: {native.os_name()}")
    click.echo(f"Kernel: {native.kernel_version()}")
    click.echo(f"Debian-based: {native.is_debian_based()}")

    # Display diagnostics
    from core.python.display_diagnostics import DisplayDiagnostics
    from core.python.dpi_manager import DpiManager
    dm = DpiManager(config=c["config"], wine_manager=c["wine"])
    dd = DisplayDiagnostics(config=c["config"], wine_manager=c["wine"], dpi_manager=dm)
    p = prefix or c["config"].config.default_prefix
    report = dd.full_report(p)

    click.echo("")
    click.echo("== Display Session ==")
    for k, v in report["session"].items():
        click.echo(f"{k}: {v}")

    click.echo("")
    click.echo("== Display ==")
    for k, v in report["display"].items():
        click.echo(f"{k}: {v}")

    click.echo("")
    click.echo("== GNOME ==")
    for k, v in report["gnome"].items():
        click.echo(f"{k}: {v}")

    click.echo("")
    click.echo("== Wine ==")
    for k, v in report["wine"].items():
        click.echo(f"{k}: {v}")

    click.echo("")
    click.echo("== Fonts ==")
    for k, v in report["fonts"].items():
        click.echo(f"{k}: {v}")

    click.echo("")
    wi = c["wine"].detect()
    click.echo(f"Wine installed: {wi.installed}")
    if wi.installed:
        click.echo(f"Wine binary: {wi.binary}")
        click.echo(f"Wine version: {wi.version}")
    click.echo(f"Missing deps: {', '.join(c['wine'].check_dependencies()) or 'none'}")
    click.echo(f"Config path: {c['config'].path}")
    click.echo(f"Prefixes: {len(c['config'].config.prefixes)}")
    click.echo(f"Applications: {len(c['config'].config.applications)}")
    lib_ok = True
    try:
        native.os_name()
    except Exception as e:
        lib_ok = False
        click.echo(f"Native core error: {e}")
    click.echo(f"Native core: {'ok' if lib_ok else 'FAILED'}")


@cli.command()
@click.argument("exe", type=click.Path())
@click.option("--prefix", "prefix", default=None, help="Wine prefix name")
@click.option("--arg", "extra_args", multiple=True, help="Extra argument to pass to the exe")
@click.option("--background", is_flag=True, help="Run in background")
@click.option("--wait/--no-wait", default=True, help="Wait for completion")
def launch(exe, prefix, extra_args, background, wait):
    """Launch a Windows executable via Wine."""
    c = _ctx()
    try:
        res = c["launcher"].launch(exe, prefix=prefix, args=list(extra_args),
                                  wait=(wait and not background),
                                  background=background)
    except Exception as e:
        raise click.ClickException(str(e))
    click.echo(f"Started run {res.run_id} (PID {res.pid})")
    if res.exit_code is not None:
        click.echo(f"Exit code: {res.exit_code}")
    click.echo(f"Log: {res.log_path}")


# ---------- prefix ----------
@cli.group()
def prefix():
    """Manage Wine prefixes."""


@prefix.command("create")
@click.argument("name")
@click.option("--arch", default="win64", type=click.Choice(["win32", "win64"]))
@click.option("--path", default=None, help="Custom prefix path")
def prefix_create(name, arch, path):
    try:
        pc = _ctx()["prefix"].create(name, architecture=arch, path=path)
    except Exception as e:
        raise click.ClickException(str(e))
    click.echo(f"Created prefix '{pc.name}' ({pc.architecture}) -> {pc.resolved_path()}")


@prefix.command("list")
def prefix_list():
    c = _ctx()
    rows = c["prefix"].list_prefixes()
    if not rows:
        click.echo("No prefixes configured.")
        return
    click.echo(f"{'NAME':<20}{'ARCH':<10}{'PATH'}")
    for p in rows:
        click.echo(f"{p.name:<20}{p.architecture:<10}{p.resolved_path()}")


@prefix.command("remove")
@click.argument("name")
@click.option("--delete-files", is_flag=True, help="Also delete prefix directory")
@click.option("--yes", is_flag=True, help="Confirm deletion")
def prefix_remove(name, delete_files, yes):
    if delete_files and not yes:
        raise click.ClickException("Pass --yes to confirm deletion of prefix files.")
    try:
        pc = _ctx()["prefix"].remove(name, delete_files=delete_files, confirm=yes)
    except Exception as e:
        raise click.ClickException(str(e))
    click.echo(f"Removed prefix '{pc.name}'")


@prefix.command("backup")
@click.argument("name")
@click.option("--dest", default=None)
def prefix_backup(name, dest):
    try:
        out = _ctx()["prefix"].backup(name, dest)
    except Exception as e:
        raise click.ClickException(str(e))
    click.echo(f"Backup created: {out}")


@prefix.command("restore")
@click.argument("archive", type=click.Path(exists=True))
@click.option("--name", default=None)
def prefix_restore(archive, name):
    try:
        out = _ctx()["prefix"].restore(archive, name)
    except Exception as e:
        raise click.ClickException(str(e))
    click.echo(f"Restored prefix to: {out}")


# ---------- process ----------
@cli.group()
def process():
    """Manage running processes."""


@process.command("list")
def process_list():
    c = _ctx()
    runs = c["process"].list_runs()
    if runs:
        click.echo(f"{'RUN_ID':<14}{'PID':<8}{'STATUS':<10}{'EXE'}")
        for r in runs:
            status = "running" if not r.get("finished") else f"exit {r.get('exit_code')}"
            click.echo(f"{r.get('run_id'):<14}{r.get('pid'):<8}{status:<10}{r.get('exe')}")
    click.echo("")
    click.echo("Live Wine processes:")
    for p in c["process"].live_wine_processes():
        click.echo(f"  {p.get('pid')}: {p.get('cmdline')}")


@process.command("stop")
@click.argument("pid", type=int)
@click.option("--force", is_flag=True)
def process_stop(pid, force):
    ok = _ctx()["process"].stop(pid, force=force)
    if not ok:
        raise click.ClickException(f"Failed to stop PID {pid}")
    click.echo(f"Stopped {pid}")


@process.command("logs")
@click.argument("run_id")
@click.option("--tail", default=50, type=int)
def process_logs(run_id, tail):
    out = _ctx()["process"].read_log(run_id, tail_lines=tail)
    click.echo(out, nl=False)


@process.command("wine")
def process_wine():
    for p in _ctx()["process"].live_wine_processes():
        click.echo(f"{p.get('pid')}: {p.get('cmdline')}")


# ---------- app ----------
@cli.group()
def app():
    """Manage application library."""


@app.command("add")
@click.argument("exe", type=click.Path())
@click.option("--name", default=None)
@click.option("--prefix", default=None)
@click.option("--icon", default=None)
def app_add(exe, name, prefix, icon):
    try:
        a = _ctx()["app"].add(exe, name=name, prefix=prefix, icon=icon)
    except Exception as e:
        raise click.ClickException(str(e))
    click.echo(f"Added application '{a.name}' (id {a.id})")


@app.command("list")
def app_list():
    apps = _ctx()["app"].list()
    if not apps:
        click.echo("No applications in library.")
        return
    click.echo(f"{'ID':<14}{'NAME':<24}{'PREFIX':<12}{'EXE'}")
    for a in apps:
        click.echo(f"{a.id:<14}{a.name:<24}{(a.prefix or '-'):<12}{a.exe_path}")


@app.command("remove")
@click.argument("app_id")
def app_remove(app_id):
    ok = _ctx()["app"].remove(app_id)
    if not ok:
        raise click.ClickException(f"Application not found: {app_id}")
    click.echo(f"Removed {app_id}")


@app.command("launch")
@click.argument("app_id")
@click.option("--background", is_flag=True)
def app_launch(app_id, background):
    try:
        res = _ctx()["app"].launch(app_id, background=background,
                                   wait=not background)
    except Exception as e:
        raise click.ClickException(str(e))
    click.echo(f"Started {app_id} run {res.run_id} (PID {res.pid})")


# ---------- config ----------
@cli.group()
def config():
    """Configuration."""


@config.command("show")
def config_show():
    import json
    c = _ctx()["config"]
    click.echo(json.dumps(c.config.to_dict() if hasattr(c.config, "to_dict") else c.config.__dict__, indent=2))


@config.command("path")
def config_path():
    click.echo(str(_ctx()["config"].path))


@config.command("init")
@click.option("--force", is_flag=True)
def config_init(force):
    c = _ctx()["config"]
    if c.path.exists() and not force:
        raise click.ClickException("Config already exists. Use --force to overwrite.")
    # load default config from data/default_config.json if present
    import os
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    default = os.path.join(root, "data", "default_config.json")
    c.reset_to_default(default if os.path.exists(default) else None)
    click.echo(f"Initialized config at {c.path}")


@cli.command()
def gui():
    """Launch the graphical interface (requires PySide6)."""
    try:
        from interface.gui.window import run_gui
    except ImportError as e:
        raise click.ClickException(str(e))
    ctx = _ctx()
    raise SystemExit(run_gui(ctx))


# ---------- settings ----------
@cli.group()
def settings():
    """Application and Wine settings."""


@settings.command("dpi")
@click.argument("prefix")
@click.argument("value", required=False, type=int)
def settings_dpi(prefix, value):
    """Get or set DPI (LogPixels) for a Wine prefix."""
    from core.python.dpi_manager import DpiManager

    c = _ctx()
    dm = DpiManager(config=c["config"], wine_manager=c["wine"])
    try:
        if value is None:
            name, dpi, pct = dm.get_info(prefix)
            click.echo(f"Prefix: {name}")
            click.echo(f"Current DPI: {dpi}")
            click.echo(f"Scaling: {pct}%")
        else:
            old_dpi = None
            try:
                old_dpi = dm.get_dpi(prefix)
            except Exception:
                old_dpi = None
            new_dpi = dm.set_dpi(prefix, value)
            click.echo(f"Prefix: {prefix}")
            if old_dpi is not None:
                click.echo(f"Previous DPI: {old_dpi} ({dm.scaling_percent(old_dpi)}%)")
            click.echo(f"New DPI: {new_dpi} ({dm.scaling_percent(new_dpi)}%)")
            if old_dpi is not None and old_dpi != new_dpi:
                click.echo("Status: changed")
            else:
                click.echo("Status: set")
    except Exception as e:
        raise click.ClickException(str(e))


def main():
    return cli()


if __name__ == "__main__":
    raise SystemExit(main())