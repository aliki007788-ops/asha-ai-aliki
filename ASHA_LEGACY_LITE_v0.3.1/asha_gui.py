# -*- coding: utf-8 -*-
"""Lightweight Tk desktop interface for ASHA Legacy Lite."""
from __future__ import print_function

import os
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog

from asha_core.app import AshaApp
from asha_core.documents import import_user_file

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BG = "#0b1020"
PANEL = "#121a2b"
PANEL_2 = "#1a263b"
TEXT = "#e8eef8"
MUTED = "#9aa9bd"
ACCENT = "#55b6cf"
GREEN = "#65c99a"


class AshaWindow(object):
    def __init__(self, root):
        self.root = root
        self.app = AshaApp(BASE_DIR)
        self.results = queue.Queue()
        self.busy = False
        self.root.title("ASHA Legacy Lite 0.3.1")
        self.root.geometry("940x650")
        self.root.minsize(760, 520)
        self.root.configure(bg=BG)
        self._style()
        self._layout()
        self.show_page("chat")
        self.root.after(120, self._poll_results)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Tahoma", 9))
        style.configure("TButton", background=PANEL_2, foreground=TEXT, padding=7, font=("Tahoma", 9))
        style.map("TButton", background=[("active", "#263b58")])
        style.configure("TEntry", fieldbackground=PANEL_2, foreground=TEXT, insertcolor=TEXT)
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL_2, foreground=TEXT, padding=(12, 7))

    def _layout(self):
        header = tk.Frame(self.root, bg=PANEL, height=62)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="ASHA", bg=PANEL, fg=ACCENT,
                 font=("Tahoma", 19, "bold")).pack(side="right", padx=18)
        tk.Label(header, text="هوش محلی، مهارت‌های قابل توسعه",
                 bg=PANEL, fg=TEXT, font=("Tahoma", 10)).pack(side="right", padx=4)
        self.engine_label = tk.Label(header, text=self._engine_status(), bg=PANEL,
                                     fg=GREEN, font=("Tahoma", 9))
        self.engine_label.pack(side="left", padx=16)

        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True, padx=10, pady=10)
        self.sidebar = tk.Frame(body, bg=PANEL, width=160)
        self.sidebar.pack(side="right", fill="y", padx=(8, 0))
        self.sidebar.pack_propagate(False)
        self.content = tk.Frame(body, bg=BG)
        self.content.pack(side="right", fill="both", expand=True)

        nav = [
            ("گفتگو", "chat"),
            ("مهارت‌ها", "skills"),
            ("حافظه", "memory"),
            ("فضای فایل", "files"),
            ("تنظیم موتور", "settings"),
            ("وضعیت سیستم", "status")
        ]
        tk.Label(self.sidebar, text="محیط آشا", bg=PANEL, fg=MUTED,
                 font=("Tahoma", 10, "bold")).pack(fill="x", padx=12, pady=(18, 12))
        for title, page in nav:
            btn = tk.Button(self.sidebar, text=title, command=lambda p=page: self.show_page(p),
                            bg=PANEL_2, fg=TEXT, activebackground="#263b58",
                            activeforeground=TEXT, relief="flat", bd=0,
                            font=("Tahoma", 9), anchor="e", padx=14, pady=10,
                            cursor="hand2")
            btn.pack(fill="x", padx=9, pady=3)
        tk.Label(self.sidebar, text="نسخه 0.3.1\nحالت پیش‌فرض: آفلاین",
                 bg=PANEL, fg=MUTED, justify="right", font=("Tahoma", 8)).pack(side="bottom", anchor="e", padx=12, pady=12)

        footer = tk.Frame(self.root, bg=PANEL, height=28)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Label(footer, text="ASHA Legacy Lite 0.3  |  داده‌ها روی همین دستگاه ذخیره می‌شوند",
                 bg=PANEL, fg=MUTED, font=("Tahoma", 8)).pack(side="right", padx=12)

    def _engine_status(self):
        if self.app.engine.is_language_model:
            return "موتور محلی متصل"
        return "هسته فعال | مدل زبانی هنوز متصل نیست"

    def _clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    def _title(self, title, subtitle=None):
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="x", pady=(2, 10))
        tk.Label(top, text=title, bg=BG, fg=TEXT,
                 font=("Tahoma", 15, "bold"), anchor="e").pack(fill="x")
        if subtitle:
            tk.Label(top, text=subtitle, bg=BG, fg=MUTED,
                     font=("Tahoma", 9), anchor="e", justify="right").pack(fill="x", pady=(3, 0))

    def show_page(self, page):
        self._clear_content()
        self.current_page = page
        if page == "chat":
            self._show_chat()
        elif page == "skills":
            self._show_skills()
        elif page == "memory":
            self._show_memory()
        elif page == "files":
            self._show_files()
        elif page == "settings":
            self._show_settings()
        elif page == "status":
            self._show_status()

    def _show_chat(self):
        self._title("گفتگوی آشا", "برای مهارت‌های عملی از فرمان‌های راهنما استفاده کنید. موتور زبانی در این نسخه اختیاری است.")
        wrap = tk.Frame(self.content, bg=PANEL, bd=0)
        wrap.pack(fill="both", expand=True)
        # Keep the chat transcript selectable. Editing is blocked by _chat_key_guard,
        # while copy/select/navigation remain available on legacy Tk builds.
        copy_bar = tk.Frame(wrap, bg=PANEL)
        copy_bar.pack(fill="x", padx=8, pady=(6, 0))
        tk.Button(copy_bar, text="کپی متن انتخاب‌شده", command=self._copy_chat_selection,
                  bg=PANEL_2, fg=TEXT, activebackground="#263b58",
                  relief="flat", bd=0, font=("Tahoma", 8), padx=9, pady=5).pack(side="right", padx=3)
        tk.Button(copy_bar, text="کپی همه گفتگو", command=self._copy_chat_all,
                  bg=PANEL_2, fg=TEXT, activebackground="#263b58",
                  relief="flat", bd=0, font=("Tahoma", 8), padx=9, pady=5).pack(side="right", padx=3)
        tk.Label(copy_bar, text="انتخاب با ماوس | Ctrl+C | راست‌کلیک برای کپی",
                 bg=PANEL, fg=MUTED, font=("Tahoma", 8)).pack(side="left", padx=4)

        self.chat_text = tk.Text(wrap, bg=PANEL, fg=TEXT, insertbackground=TEXT,
                                 font=("Tahoma", 10), wrap="word", relief="flat",
                                 padx=12, pady=12, state="normal", takefocus=True)
        self.chat_text.pack(fill="both", expand=True)
        self.chat_text.bind("<KeyPress>", self._chat_key_guard)
        self.chat_text.bind("<<Paste>>", lambda event: "break")
        self.chat_text.bind("<<Cut>>", lambda event: "break")
        self.chat_text.bind("<Button-3>", self._show_chat_context_menu)
        self.chat_text.tag_configure("user", foreground=ACCENT, justify="right", spacing1=8, spacing3=3)
        self.chat_text.tag_configure("asha", foreground=TEXT, justify="right", spacing1=2, spacing3=10)
        self.chat_text.tag_configure("system", foreground=MUTED, justify="right", spacing1=5, spacing3=5)
        history = self.app.store.get_history(self.app.session_id)
        if history:
            for item in history:
                self._append_chat("شما" if item["role"] == "user" else "آشا", item["content"],
                                  "user" if item["role"] == "user" else "asha")
        else:
            self._append_chat("آشا", "سلام. هسته محلی آماده است. برای دیدن قابلیت‌ها /help را وارد کنید.", "asha")
        compose = tk.Frame(self.content, bg=BG)
        compose.pack(fill="x", pady=(8, 0))
        self.input = tk.Entry(compose, bg=PANEL_2, fg=TEXT, insertbackground=TEXT,
                              relief="flat", font=("Tahoma", 10), justify="right")
        self.input.pack(side="right", fill="x", expand=True, ipady=9, padx=(0, 7))
        self.input.bind("<Return>", lambda event: self.send())
        self.send_button = tk.Button(compose, text="ارسال", command=self.send,
                                     bg=ACCENT, fg="#06121b", activebackground="#7ed2e3",
                                     relief="flat", bd=0, font=("Tahoma", 9, "bold"), padx=18, pady=8)
        self.send_button.pack(side="left")

    def _append_chat(self, speaker, message, tag):
        if not hasattr(self, "chat_text") or not self.chat_text.winfo_exists():
            return
        self.chat_text.insert("end", speaker + "\n", tag)
        self.chat_text.insert("end", message + "\n\n", tag)
        self.chat_text.see("end")

    def _chat_key_guard(self, event):
        """Block transcript edits while preserving selection, navigation and copy."""
        control = bool(event.state & 0x4)  # Control on Windows/X11 Tk
        shift = bool(event.state & 0x1)
        key = event.keysym

        if control and key.lower() == "c":
            self._copy_chat_selection()
            return "break"
        if control and key.lower() == "a":
            self.chat_text.tag_remove("sel", "1.0", "end")
            self.chat_text.tag_add("sel", "1.0", "end-1c")
            return "break"
        if control and key == "Insert":
            self._copy_chat_selection()
            return "break"

        # Navigation keys are allowed; all printable/editing keys are blocked.
        navigation = set(("Left", "Right", "Up", "Down", "Home", "End",
                          "Prior", "Next", "Shift_L", "Shift_R", "Control_L",
                          "Control_R", "Escape"))
        if key in navigation or (shift and key in navigation):
            return None
        return "break"

    def _copy_chat_selection(self):
        try:
            text = self.chat_text.get("sel.first", "sel.last")
        except tk.TclError:
            messagebox.showinfo("کپی گفتگو", "ابتدا بخشی از متن گفتگو را انتخاب کنید.", parent=self.root)
            return "break"
        self._set_clipboard_text(text)
        return "break"

    def _copy_chat_all(self):
        text = self.chat_text.get("1.0", "end-1c")
        self._set_clipboard_text(text)

    def _set_clipboard_text(self, text):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.root.update_idletasks()
            old_title = self.root.title()
            self.root.title("ASHA Legacy Lite 0.3.1 — متن کپی شد")
            self.root.after(1800, lambda: self.root.title(old_title) if self.root.winfo_exists() else None)
        except tk.TclError as exc:
            messagebox.showerror("خطای کلیپ‌بورد", "کپی انجام نشد: {}".format(exc), parent=self.root)

    def _show_chat_context_menu(self, event):
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="کپی متن انتخاب‌شده", command=self._copy_chat_selection)
        menu.add_command(label="کپی همه گفتگو", command=self._copy_chat_all)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()
        return "break"

    def send(self):
        if self.busy:
            return
        text = self.input.get().strip()
        if not text:
            return
        if text == "/quit":
            self.close()
            return
        self.input.delete(0, "end")
        self._append_chat("شما", text, "user")
        self.busy = True
        self.send_button.configure(state="disabled", text="...")
        def worker():
            try:
                result = self.app.process(text)
            except Exception as exc:
                result = "خطای داخلی: {}".format(exc)
            self.results.put(result)
        threading.Thread(target=worker, daemon=True).start()

    def _poll_results(self):
        try:
            while True:
                result = self.results.get_nowait()
                if hasattr(self, "chat_text") and self.chat_text.winfo_exists():
                    self._append_chat("آشا", result, "asha")
                self.busy = False
                if hasattr(self, "send_button") and self.send_button.winfo_exists():
                    self.send_button.configure(state="normal", text="ارسال")
        except queue.Empty:
            pass
        self.root.after(120, self._poll_results)

    def _show_skills(self):
        self._title("مهارت‌های فعال", "مهارت‌ها در این نسخه داخلی و محدود هستند؛ اجرای کد دلخواه یا نصب افزونه ناشناس فعال نیست.")
        rows = self.app.store.list_skills()
        for row in rows:
            card = tk.Frame(self.content, bg=PANEL, padx=12, pady=10)
            card.pack(fill="x", pady=4)
            tk.Label(card, text=row["title"], bg=PANEL, fg=TEXT,
                     font=("Tahoma", 10, "bold"), anchor="e").pack(fill="x")
            tk.Label(card, text=row["description"], bg=PANEL, fg=MUTED,
                     font=("Tahoma", 9), anchor="e", justify="right").pack(fill="x", pady=(4, 0))
        note = tk.Label(self.content, text="فرمان‌ها: /calc  |  /summarize  |  /csv  |  /json  |  /read  |  /write",
                        bg=BG, fg=ACCENT, font=("Tahoma", 9), anchor="e")
        note.pack(fill="x", pady=12)

    def _show_memory(self):
        self._title("حافظه و یادگیری", "حافظه پایدار فقط با رضایت صریح شما فعال می‌شود. ثبت نمونه ترجیحی، وزن‌های مدل را تغییر نمی‌دهد.")
        bar = tk.Frame(self.content, bg=BG)
        bar.pack(fill="x", pady=4)
        tk.Button(bar, text="فعال‌سازی رضایت ۳۰ روزه", command=self._grant_consent,
                  bg=GREEN, fg="#07150f", relief="flat", padx=10, pady=7).pack(side="right", padx=3)
        tk.Button(bar, text="لغو رضایت", command=self._revoke_consent,
                  bg=PANEL_2, fg=TEXT, relief="flat", padx=10, pady=7).pack(side="right", padx=3)
        tk.Button(bar, text="لغو و حذف حافظه‌ها", command=self._revoke_delete,
                  bg="#713b48", fg=TEXT, relief="flat", padx=10, pady=7).pack(side="right", padx=3)
        self.memory_box = tk.Listbox(self.content, bg=PANEL, fg=TEXT, relief="flat",
                                     font=("Tahoma", 9), selectbackground="#284763")
        self.memory_box.pack(fill="both", expand=True, pady=8)
        self._refresh_memories()
        cmd = tk.Frame(self.content, bg=BG)
        cmd.pack(fill="x")
        self.memory_entry = tk.Entry(cmd, bg=PANEL_2, fg=TEXT, insertbackground=TEXT,
                                     relief="flat", font=("Tahoma", 9), justify="right")
        self.memory_entry.pack(side="right", fill="x", expand=True, ipady=7)
        tk.Button(cmd, text="ذخیره یادداشت", command=self._remember_from_ui,
                  bg=ACCENT, fg="#07131a", relief="flat", padx=10).pack(side="left", padx=5)
        tk.Button(cmd, text="حذف انتخاب‌شده", command=self._forget_selected,
                  bg=PANEL_2, fg=TEXT, relief="flat", padx=10).pack(side="left")

    def _refresh_memories(self):
        self.memory_box.delete(0, "end")
        self.memory_rows = self.app.store.search_memories("")
        for row in self.memory_rows:
            self.memory_box.insert("end", "[{}] {}".format(row["memory_id"], row["content"][:150]))

    def _grant_consent(self):
        self.app.store.grant_memory_consent(30)
        messagebox.showinfo("حافظه آشا", "رضایت ذخیره حافظه برای حداکثر ۳۰ روز فعال شد.")

    def _revoke_consent(self):
        self.app.store.revoke_memory_consent(delete_items=False)
        self._refresh_memories()
        messagebox.showinfo("حافظه آشا", "رضایت لغو شد؛ حافظه‌های وابسته دیگر بازیابی نمی‌شوند.")

    def _revoke_delete(self):
        if messagebox.askyesno("تأیید حذف", "رضایت لغو و حافظه‌های مرتبط حذف شوند؟"):
            self.app.store.revoke_memory_consent(delete_items=True)
            self._refresh_memories()
            messagebox.showinfo("حافظه آشا", "حافظه‌های مدیریت‌شده حذف شدند. حذف نسخه پشتیبان خارج از برنامه تضمین نمی‌شود.")

    def _remember_from_ui(self):
        text = self.memory_entry.get().strip()
        if not text:
            return
        try:
            mid = self.app.store.remember(text)
            self.memory_entry.delete(0, "end")
            self._refresh_memories()
            messagebox.showinfo("حافظه آشا", "ذخیره شد: {}".format(mid))
        except Exception as exc:
            messagebox.showwarning("ذخیره نشد", str(exc) + "\nابتدا رضایت ۳۰ روزه را فعال کنید.")

    def _forget_selected(self):
        selection = self.memory_box.curselection()
        if not selection:
            return
        row = self.memory_rows[selection[0]]
        if messagebox.askyesno("حذف حافظه", "این حافظه حذف شود؟"):
            self.app.store.forget(row["memory_id"])
            self._refresh_memories()

    def _show_files(self):
        self._title("فضای کاری و اسناد", "ورود TXT، MD، CSV، JSON، DOCX، XLSX و PDF؛ اجرای فایل‌ها و ماکروها ممنوع است.")
        bar = tk.Frame(self.content, bg=BG)
        bar.pack(fill="x")
        self.file_list = tk.Listbox(bar, bg=PANEL, fg=TEXT, relief="flat", font=("Tahoma", 9), height=14)
        self.file_list.pack(side="right", fill="both", expand=True)
        btns = tk.Frame(bar, bg=BG)
        btns.pack(side="left", fill="y", padx=8)
        tk.Button(btns, text="وارد کردن سند", command=self._import_file, bg=ACCENT, fg="#07131a", relief="flat").pack(fill="x", pady=3)
        tk.Button(btns, text="به‌روزرسانی", command=self._refresh_files, bg=PANEL_2, fg=TEXT, relief="flat").pack(fill="x", pady=3)
        tk.Button(btns, text="خواندن / تحلیل", command=self._read_selected_file, bg=PANEL_2, fg=TEXT, relief="flat").pack(fill="x", pady=3)
        tk.Button(btns, text="ساخت فایل", command=self._create_file, bg=PANEL_2, fg=TEXT, relief="flat").pack(fill="x", pady=3)
        self.file_output = tk.Text(self.content, bg=PANEL, fg=TEXT, height=10, relief="flat", wrap="word", font=("Tahoma", 9))
        self.file_output.pack(fill="both", expand=True, pady=8)
        self._refresh_files()

    def _refresh_files(self):
        self.file_list.delete(0, "end")
        self.file_names = sorted([x for x in os.listdir(self.app.workspace) if os.path.isfile(os.path.join(self.app.workspace, x))])
        for name in self.file_names:
            self.file_list.insert("end", name)

    def _import_file(self):
        path = filedialog.askopenfilename(
            parent=self.root,
            title="انتخاب سند برای ورود به فضای کاری آشا",
            filetypes=[
                ("اسناد پشتیبانی‌شده", "*.txt *.md *.csv *.json *.log *.docx *.xlsx *.pdf"),
                ("همه فایل‌ها", "*.*")
            ])
        if not path:
            return
        try:
            name = import_user_file(path, self.app.workspace)
            self.app.store.audit("file.imported", name)
            self._refresh_files()
            messagebox.showinfo("ورود سند", "سند وارد شد: {}".format(name))
        except Exception as exc:
            messagebox.showerror("ورود سند ناموفق", str(exc))

    def _read_selected_file(self):
        selection = self.file_list.curselection()
        if not selection:
            return
        try:
            data = self.app._read_document_result(self.file_names[selection[0]])
            self.file_output.delete("1.0", "end")
            self.file_output.insert("1.0", data)
        except Exception as exc:
            messagebox.showerror("خطا", str(exc))

    def _create_file(self):
        name = simpledialog.askstring("ساخت فایل", "نام فایل (مثلاً notes.txt):", parent=self.root)
        if not name:
            return
        content = simpledialog.askstring("محتوای فایل", "متن فایل:", parent=self.root)
        if content is None:
            return
        from asha_core.skills import write_text_file
        try:
            write_text_file(self.app.workspace, name, content)
            self._refresh_files()
            messagebox.showinfo("فضای کاری", "فایل ساخته شد.")
        except Exception as exc:
            messagebox.showerror("خطا", str(exc))

    def _show_settings(self):
        self._title("تنظیم موتور زبانی", "به‌صورت پیش‌فرض مدل متصل نیست؛ فقط IP حلقه‌بسته 127.0.0.1 یا ::1 مجاز است.")
        current = self.app.config
        form = tk.Frame(self.content, bg=PANEL, padx=14, pady=14)
        form.pack(fill="x")
        tk.Label(form, text="حالت موتور", bg=PANEL, fg=TEXT, anchor="e").pack(fill="x")
        self.engine_var = tk.StringVar(value=current.get("engine", "offline"))
        combo = ttk.Combobox(form, textvariable=self.engine_var, values=("offline", "local_openai"), state="readonly")
        combo.pack(fill="x", pady=(4, 10))
        tk.Label(form, text="نشانی موتور محلی", bg=PANEL, fg=TEXT, anchor="e").pack(fill="x")
        self.endpoint_var = tk.StringVar(value=current.get("endpoint", "http://127.0.0.1:8080/v1/chat/completions"))
        ttk.Entry(form, textvariable=self.endpoint_var).pack(fill="x", pady=(4, 10))
        tk.Label(form, text="نام مدل در سرور محلی", bg=PANEL, fg=TEXT, anchor="e").pack(fill="x")
        self.model_var = tk.StringVar(value=current.get("model", "local-model"))
        ttk.Entry(form, textvariable=self.model_var).pack(fill="x", pady=(4, 10))
        tk.Button(form, text="ذخیره تنظیمات", command=self._save_settings,
                  bg=ACCENT, fg="#07131a", relief="flat", padx=14, pady=8).pack(anchor="e")
        tk.Label(self.content, text="نکته: فقط IP حلقه‌بسته 127.0.0.1 یا ::1 مجاز است؛ پراکسی و redirect غیرفعال‌اند. مدل همراه بسته نیست.",
                 bg=BG, fg=MUTED, justify="right", anchor="e", wraplength=650).pack(fill="x", pady=10)

    def _save_settings(self):
        config = {"engine": self.engine_var.get(), "endpoint": self.endpoint_var.get().strip(),
                  "model": self.model_var.get().strip(), "timeout_seconds": 90}
        try:
            self.app.save_config(config)
            self.engine_label.configure(text=self._engine_status())
            messagebox.showinfo("تنظیمات", "تنظیمات ذخیره شد.")
        except Exception as exc:
            messagebox.showerror("تنظیمات نامعتبر", str(exc))

    def _show_status(self):
        self._title("وضعیت سیستم آشا", "اطلاعات منابع، هسته محلی و موتور زبانی")
        status = self.app.status()
        for key, value in status.items():
            card = tk.Frame(self.content, bg=PANEL, padx=12, pady=8)
            card.pack(fill="x", pady=3)
            tk.Label(card, text=str(value), bg=PANEL, fg=TEXT, font=("Tahoma", 9)).pack(side="left")
            tk.Label(card, text=key, bg=PANEL, fg=MUTED, font=("Tahoma", 9, "bold")).pack(side="right")
        tk.Label(self.content, text="قابلیت‌های اسناد در این نسخه افزوده شده‌اند؛ موتور زبانی همچنان اختیاری است.",
                 bg=BG, fg=ACCENT, font=("Tahoma", 9), anchor="e").pack(fill="x", pady=12)

    def close(self):
        try:
            self.app.close()
        finally:
            self.root.destroy()


def main():
    root = tk.Tk()
    AshaWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
