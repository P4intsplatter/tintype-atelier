"""setup_python.py: gives this project its own Python with the right packages, whatever "python" means on this computer.
  python setup_python.py      once, from any Python 3: finds Python 3.11 to 3.14, makes .venv in this folder and installs requirements.txt into it. Safe to run again.
The other scripts call enter() before they load numpy or Pillow. It moves them into .venv, so "python run.py ..." works from any Python."""
import importlib.util, os, re, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); VENV = os.path.join(ROOT, '.venv'); EXE = os.path.join(VENV, 'Scripts', 'python.exe')
LOW, HIGH = (3, 11), (3, 14)      # the versions that the packages in requirements.txt have ready-made Windows builds for; the lowest one found is used, because the pictures were made on 3.11
same = lambda a, b: os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def enter():
    """starts this same command again in .venv, unless it is there already; without .venv, any Python that has the packages will do"""
    a = getattr(sys, 'orig_argv', [sys.executable] + sys.argv)[1:]
    if a and os.path.exists(EXE) and not same(sys.prefix, VENV):
        p = subprocess.Popen([EXE] + a)
        while True:
            try: sys.exit(p.wait())
            except KeyboardInterrupt: pass      # Ctrl+C reaches the script too; let it stop its image server and give back the graphics card first
    if not all(map(importlib.util.find_spec, ('numpy', 'scipy', 'PIL'))):
        sys.exit(f'This Python ({sys.version.split()[0]}) does not have the packages this project needs. Run this once, then try again:\n  python "{os.path.join(ROOT, "setup_python.py")}"')


def version(exe):
    """(3, 11) for a 64-bit Python that starts, otherwise None"""
    try: r = subprocess.run([exe, '-I', '-c', 'import sys; print(*sys.version_info[:2], sys.maxsize > 2**32)'], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired): return None
    v = r.stdout.split(); return (int(v[0]), int(v[1])) if r.returncode == 0 and v[2:] == ['True'] else None


def fits(v): return v is not None and LOW <= v <= HIGH


def find():
    """the lowest fitting Python on this computer: this one, or one that the py launcher knows"""
    try: listed = re.findall(r'[A-Za-z]:\\.*?\.exe', subprocess.run(['py', '-0p'], capture_output=True, text=True, timeout=30).stdout)
    except (OSError, subprocess.TimeoutExpired): listed = []
    good = [(v, p) for p in dict.fromkeys([sys.executable] + listed) for v in [version(p)] if fits(v)]; return min(good) if good else (None, None)


def setup():
    if not fits(version(EXE)):
        if os.path.isdir(VENV) and os.listdir(VENV) and not os.path.exists(os.path.join(VENV, 'pyvenv.cfg')): sys.exit(f'{VENV} is there, but it is not a Python folder. Move it away first.')
        v, exe = find()
        if not exe: sys.exit(f'No 64-bit Python {LOW[0]}.{LOW[1]} to {HIGH[0]}.{HIGH[1]} found. Install one from python.org (it can stay beside Python {sys.version.split()[0]}), then run this again.')
        print(f'making .venv with Python {v[0]}.{v[1]}', flush=True)
        if subprocess.run([exe, '-m', 'venv', '--clear', VENV]).returncode: sys.exit('.venv could not be made; see the message above')
    if subprocess.run([EXE, '-m', 'pip', 'install', '--disable-pip-version-check', '--only-binary', ':all:', '-r', os.path.join(ROOT, 'requirements.txt')]).returncode: sys.exit('the packages could not be installed; see the message above')
    if subprocess.run([EXE, '-c', 'import numpy, scipy.ndimage, PIL.Image, sys; print("ready: Python", sys.version.split()[0], "with numpy", numpy.__version__, "scipy", scipy.__version__, "pillow", PIL.__version__)']).returncode: sys.exit('the packages were installed but do not load; see the message above')


if __name__ == '__main__': setup()
