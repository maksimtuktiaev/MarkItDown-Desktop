import json
import os
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading

from markitdown import MarkItDown


NAME = "MarkItDown Desktop"


def result_directory():
    if sys.platform == "win32":
        return Path(os.environ["LOCALAPPDATA"]) / NAME / "Results"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / NAME / "Results"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share") / "markitdown-desktop/results"


def convert(engine, source, destination):
    if not source.is_file():
        raise ValueError("Выберите существующий файл.")
    markdown = engine.convert_local(str(source)).markdown
    if not markdown or not markdown.strip():
        raise ValueError("Текст не извлечён. Для сканов PDF может понадобиться OCR.")
    destination.mkdir(parents=True, exist_ok=True)
    index = 1
    while True:
        suffix = "" if index == 1 else f" ({index})"
        output = destination / f"{source.stem}{suffix}.md"
        try:
            stream = output.open("x", encoding="utf-8", newline="\n")
        except FileExistsError:
            index += 1
            continue
        try:
            with stream:
                stream.write(markdown)
        except OSError:
            output.unlink(missing_ok=True)
            raise
        return output


def reveal(path, select=False):
    if sys.platform == "win32":
        if select:
            subprocess.Popen(f'explorer.exe /select,"{path}"')
        else:
            os.startfile(path)
        return
    if sys.platform == "darwin":
        subprocess.Popen(["open", "-R", str(path)] if select else ["open", str(path)])
        return
    if select:
        try:
            reply = subprocess.run(
                ["gdbus", "call", "--session", "--dest", "org.freedesktop.FileManager1",
                 "--object-path", "/org/freedesktop/FileManager1", "--method",
                 "org.freedesktop.FileManager1.ShowItems", json.dumps([path.as_uri()]), ""],
                capture_output=True, timeout=3,
            )
            if reply.returncode == 0:
                return
        except (OSError, subprocess.TimeoutExpired):
            pass
    subprocess.Popen(["xdg-open", str(path.parent if select else path)])


def run_window():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from tkinterdnd2 import DND_FILES, TkinterDnD

    root = TkinterDnD.Tk()
    root.title(NAME)
    root.geometry("620x350")
    root.minsize(520, 300)
    icon_path = Path(__file__).with_name("MarkItDown.png")
    if icon_path.is_file():
        icon = tk.PhotoImage(file=icon_path)
        root.iconphoto(True, icon)
    folder = result_directory()
    events = queue.Queue()
    status = tk.StringVar(value="PDF, Word, Excel, PowerPoint и другие поддерживаемые форматы")
    frame = ttk.Frame(root, padding=24)
    frame.pack(fill="both", expand=True)
    ttk.Label(frame, text="Конвертер в Markdown", font=("TkDefaultFont", 19, "bold")).pack(anchor="w")
    zone = ttk.LabelFrame(frame, padding=20)
    zone.pack(fill="both", expand=True, pady=16)
    hint = ttk.Label(zone, text="Перетащите файлы сюда")
    hint.pack(pady=(14, 10))

    def open_results(path=None):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            reveal(path or folder, select=path is not None)
        except OSError as error:
            messagebox.showerror(NAME, str(error), parent=root)

    def work(paths):
        errors = []
        last = None
        count = 0
        try:
            engine = MarkItDown()
            for source in paths:
                events.put(("status", f"Преобразование: {source.name}"))
                try:
                    last = convert(engine, source, folder)
                    count += 1
                except Exception as error:
                    errors.append(f"{source.name}\n{error}")
        except Exception as error:
            errors.append(str(error))
        events.put(("done", (last, count, len(paths), errors)))

    def poll():
        try:
            kind, payload = events.get_nowait()
        except queue.Empty:
            root.after(100, poll)
            return
        if kind == "status":
            status.set(payload)
            root.after(100, poll)
            return
        last, count, total, errors = payload
        choose.state(["!disabled"])
        status.set(f"Готово: {count} из {total}")
        if errors:
            messagebox.showwarning("Ошибки преобразования", "\n\n".join(errors[:5]), parent=root)
        if last:
            root.after_idle(lambda: open_results(last))

    def submit(paths):
        if not paths or choose.instate(["disabled"]):
            return
        choose.state(["disabled"])
        threading.Thread(target=work, args=([Path(path) for path in paths],)).start()
        root.after(100, poll)

    def dropped(event):
        submit(root.tk.splitlist(event.data))

    choose = ttk.Button(zone, text="Выбрать файлы…",
                        command=lambda: submit(filedialog.askopenfilenames(parent=root)))
    choose.pack()
    for widget in (root, frame, zone, hint, choose):
        widget.drop_target_register(DND_FILES)
        widget.dnd_bind("<<Drop>>", dropped)
    ttk.Label(frame, textvariable=status).pack(anchor="w")
    ttk.Button(frame, text="Открыть папку результатов", command=open_results).pack(anchor="w", pady=(10, 0))

    def close():
        if choose.instate(["disabled"]):
            messagebox.showinfo(NAME, "Дождитесь завершения преобразования.", parent=root)
        else:
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)
    if "--smoke-test-window" in sys.argv:
        root.after(500, root.destroy)
    root.mainloop()


def self_test(report):
    engine = MarkItDown()
    with tempfile.TemporaryDirectory() as directory:
        folder = Path(directory)
        source = folder / "Проверка.html"
        source.write_text("<h1>MarkItDown installer test</h1>", encoding="utf-8")
        first = convert(engine, source, folder)
        second = convert(engine, source, folder)
        if "# MarkItDown installer test" not in first.read_text(encoding="utf-8") or first == second:
            raise RuntimeError("Conversion test failed.")
    Path(report).write_text("OK", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--self-test":
        self_test(sys.argv[2])
    else:
        run_window()
