"""
The Settings window.
"""

import gc
import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from types import SimpleNamespace

from leapp_functions import leapp
from leapp_functions.app import artifact_list, history
from leapp_functions.app.gui.custom_widgets import (GAP, MARGIN, Caption, Card, Field,
                                                    LabeledEntry, ModalWindow, OutlineButton)

BUTTON_GAP = 8
APPEARANCES = (("dark", "Dark"), ("light", "Light"))
HISTORY_TEXT = "Enable saving paths as recent history"
HISTORY_HINT = ("Recent extraction and output paths are shared by every LEAPP tool. Each finished "
                "run is also recorded under this tool's name, for LAVA to list on its welcome "
                "screen.")
CUSTOM_HINT = ("Artifacts in this folder are loaded with the built-in ones, as the command "
               "line's --custom_artifacts_path does. Custom modules cannot use built-in filenames "
               "or repeat artifact keys or names; they cannot replace built-in artifacts. "
               "The folder is not saved: it lasts until the program is closed.")
RECURSIVE_TEXT = "Recursive: also load the artifacts of every folder under it"
RECURSIVE_HINT = ("As the command line's --custom_artifacts_recursive. __pycache__ and hidden "
                  "folders are left out, and two files defining the same artifact key are "
                  "refused.")
CUSTOM_POLL = 50  # milliseconds between looks at the thread loading the artifacts
SPINNER_SIZE = 16
SPINNER_STEP = 50  # milliseconds between two turns of the spinner


class Spinner(tk.Canvas):
    """ A turning arc, drawn rather than loaded so it needs no image file. """

    def __init__(self, parent, background, foreground, size=SPINNER_SIZE):
        super().__init__(parent, width=size, height=size, bg=background, highlightthickness=0)
        self.arc = self.create_arc(2, 2, size - 2, size - 2, start=90, extent=270, style="arc",
                                   outline=foreground, width=2)
        self.job = None
        self.bind("<Destroy>", lambda _event: self.stop())

    def start(self):
        """ Start turning. """
        if self.job is None:
            self.turn()

    def turn(self):
        """ One step of the turn. """
        self.itemconfigure(self.arc, start=(float(self.itemcget(self.arc, "start")) - 30) % 360)
        self.job = self.after(SPINNER_STEP, self.turn)

    def stop(self):
        """ Stop turning. """
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None


def custom_status(artifacts):
    """ What the Settings window says of the custom artifacts folder applied. """
    if not artifacts.custom_path:
        return "No custom artifacts folder applied."
    count = len(artifacts.custom)
    where = " from the folder and those under it" if artifacts.custom_recursive else ""
    return (f"{count} custom artifact{'' if count == 1 else 's'} applied{where} "
            f"({len(artifacts.loader):,} artifacts loaded in all).")


class SettingsControl:
    """ Opens the Settings window, and keeps it with the main window while it is open. """

    def __init__(self, app):
        self.app = app
        self.window = None
        self.loading = None  # the thread loading the artifacts with a custom folder, if any
        # whether the next folder applied is loaded with its subfolders; not saved, as the folder
        self.recursive = app.app_state.artifacts.custom_recursive
        app.bind("<Map>", self.on_minimize)
        app.bind("<Unmap>", self.on_minimize)
        app.bind("<Activate>", self.on_activate)
        app.bind("<<OpenSettings>>", lambda _event: self.open())

    def opened(self):
        """ The Settings window if it is open. """
        if self.window is not None and self.window.winfo_exists():
            return self.window
        return None

    def modal(self):
        """ The window open above the main one, if any: Settings, or another, such as the window
        of the secrets. """
        for child in self.app.winfo_children():
            if isinstance(child, ModalWindow):
                return child
        return None

    def open(self):
        """ Open the Settings window, or bring it to the front if it is already open. Another window
        open above the main one is brought to the front instead: it must be closed first. """
        window = self.modal()
        if window is not None:
            window.lift()
            window.focus_set()
        else:
            self.window = SettingsWindow(self)

    def change_appearance(self, name):
        """ Save the appearance chosen and build both windows again in its colours. """
        history.set_appearance(leapp.name.lower(), name)
        self.app.appearance.use(name)
        window = self.opened()
        position = None
        if window is not None:
            position = "+" + window.geometry().split("+", 1)[1]
            window.destroy()
        self.app.build()
        self.window = SettingsWindow(self, position)

    def custom_locked(self):
        """ Why the custom artifacts folder cannot be changed now, or "". """
        if self.app.app_state.run_status != "idle":
            return "The custom artifacts folder cannot be changed once a run has started."
        return ""

    def set_recursive(self, recursive):
        """ The Recursive box has been clicked. A folder already applied is loaded again with or
        without its subfolders. """
        if self.loading is not None:
            return
        self.recursive = recursive
        artifacts = self.app.app_state.artifacts
        if artifacts.custom_path and artifacts.custom_recursive != recursive:
            # what is typed in the field and not applied yet stays there
            self.apply_custom(artifacts.custom_path, keep_field=True)

    def undo_recursive(self, path):
        """ The loading of path failed or did not start. When path is the folder applied, the
        box was changed for it: it shows again what is applied. """
        artifacts = self.app.app_state.artifacts
        if path == artifacts.custom_path:
            self.recursive = artifacts.custom_recursive
        self.refresh_window()

    def apply_custom(self, path, keep_field=False):
        """ Load the artifacts again with those of path added, its subfolders' too when
        self.recursive is set, or the built-in ones only when path is empty. Every artifact module
        is imported again, which takes seconds, so it is done on a worker thread while the windows
        keep drawing. What was selected stays selected.
        The path is used as given, Browse's and typed alike: a folder's name can begin or end
        with a space. A path of spaces only stands for none.
        keep_field: the field keeps what is typed once the folder is loaded, as when only the
        Recursive box has changed. """
        # A repeated entry binding must not undo the mode captured by the active worker.
        if self.loading is not None:
            return
        if not path.strip():
            path = ""
        artifacts = self.app.app_state.artifacts
        parent = self.opened() or self.app
        if self.custom_locked():
            self.undo_recursive(path)
            return
        # Reapplying the displayed text reloads the active source, even if a custom
        # import or another operation has changed cwd since the first Apply.
        try:
            if path and path == artifacts.custom_path:
                load_path = str(artifacts.loader.custom_root)
            else:
                load_path = artifact_list.absolute_custom_path(path) if path else ""
        except OSError as error:
            self.undo_recursive(path)
            messagebox.showerror("Custom artifacts", f"Unable to locate folder {path}:\n{error}",
                                 parent=parent)
            return
        if path and not os.path.isdir(load_path):
            self.undo_recursive(path)
            messagebox.showerror("Custom artifacts", f"This folder does not exist:\n{load_path}",
                                 parent=parent)
            return
        result = {}
        recursive = self.recursive

        def load():
            """ Touches no widget: Tk is not thread-safe. """
            try:
                result["loaded"] = artifact_list.load_artifacts(load_path, recursive)
                result["loaded"].custom_path = path  # retain the entered text for display/recovery
            except Exception as error:  # pylint: disable=broad-exception-caught
                # a custom module that fails to import, or that repeats an artifact's key, must
                # not take the window down with it: the artifacts loaded before stay in place
                result["error"] = error
            except SystemExit as error:
                # Custom exits already carry source-specific errors. An exit reaching here
                # came from built-in loading and must not be blamed on a custom module.
                result["error"] = f"Artifact loading ended with sys.exit({error.code!r})."

        # Tk variables of widgets already destroyed (the screens are built again after each
        # load) are freed here, on the main thread: freed by a collection on the worker, they
        # would call Tk from it
        gc.collect()
        self.loading = threading.Thread(target=load, daemon=True)
        self.app.app_state.artifacts_loading = True
        try:
            self.loading.start()
        except RuntimeError as error:
            self.loading = None
            self.app.app_state.artifacts_loading = False
            self.undo_recursive(path)
            messagebox.showerror("Custom artifacts", f"Unable to start loading:\n{error}",
                                 parent=parent)
            return
        self.refresh_window()
        self.app.refresh_steps()
        self.app.after(CUSTOM_POLL, self.custom_loaded, path, result, keep_field)

    def custom_loaded(self, path, result, keep_field=False):
        """ Look at the thread loading the artifacts, and put them in place once it is over. """
        if self.loading.is_alive():
            self.app.after(CUSTOM_POLL, self.custom_loaded, path, result, keep_field)
            return
        self.loading = None
        self.app.app_state.artifacts_loading = False
        parent = self.opened() or self.app
        if "loaded" not in result:
            # whatever ended the thread, the window must not stay waiting for it
            result.setdefault("error", "The loading ended without a result.")
            self.undo_recursive(path)
            self.app.refresh_steps()
            messagebox.showerror("Custom artifacts",
                                 f"Unable to load the custom artifacts:\n{result['error']}",
                                 parent=parent)
            return
        artifact_list.replace_artifacts(self.app.app_state.artifacts, result["loaded"])
        # the screens list the artifacts they were built with
        self.app.show_screen()
        self.app.refresh_steps()
        self.refresh_window(applied=not keep_field)
        if path and not result["loaded"].custom:
            messagebox.showwarning("Custom artifacts", f"No artifacts were found in:\n{path}",
                                   parent=parent)

    def refresh_window(self, applied=False):
        """ Show the custom artifacts folder as it is now in the Settings window, if open.
        applied: a folder has just been put in place, and its field shows it. """
        window = self.opened()
        if window is not None:
            window.refresh_custom(applied)

    def on_minimize(self, event):
        """ The main window has been minimised or brought back: the window above it follows it. """
        window = self.modal()
        if event.widget is self.app and window is not None:
            window.follow(event.type == tk.EventType.Map)

    def on_activate(self, event):
        """ The system has made the main window the active one when it comes back.
        While a window is open above it, that one must stay active. """
        window = self.modal()
        if event.widget is self.app and window is not None:
            window.focus_force()


class SettingsWindow(ModalWindow):
    """ The settings, in a window of its own above the main one. The main window cannot be used
    while it is open. """

    def __init__(self, control, position=None):
        super().__init__(control.app, "Settings")
        self.control = control
        self.appearance = tk.StringVar(self, value=self.app.appearance.name)
        self.build_appearance()
        self.history_enabled = tk.BooleanVar(self, value=history.is_history_enabled())
        self.clear_buttons = self.build_history()
        self.refresh_clear_buttons()
        self.custom_path = tk.StringVar(self, value=self.app.app_state.artifacts.custom_path)
        self.custom_recursive = tk.BooleanVar(self, value=control.recursive)
        self.custom = self.build_custom()
        self.refresh_custom()
        self.show(position)

    def build_appearance(self):
        """ The card to choose the colours of the windows. """
        card = Card(self, self.app, "APPEARANCE")
        card.pack(fill="x", padx=MARGIN, pady=(MARGIN, 0))
        for row, (name, text) in enumerate(APPEARANCES):
            ttk.Radiobutton(card.body, text=text, value=name, variable=self.appearance,
                            style="Card.TRadiobutton",
                            command=self.choose_appearance).pack(anchor="w",
                                                                 pady=(4 if row else 0, 0))

    def choose_appearance(self):
        """ A radio button has been clicked. """
        name = self.appearance.get()
        if name != self.app.appearance.name:
            self.app.after_idle(self.control.change_appearance, name)

    def build_history(self):
        """ The card for the history of paths shared by the LEAPPs. Returns its two Clear buttons,
        the one for this LEAPP first. """
        card = Card(self, self.app, "HISTORY")
        card.pack(fill="x", padx=MARGIN, pady=(GAP, 0))
        ttk.Checkbutton(card.body, text=HISTORY_TEXT, style="Card.TCheckbutton",
                        variable=self.history_enabled,
                        command=self.save_history_enabled).pack(anchor="w", pady=(4, 0))
        Caption(card.body, self.app, HISTORY_HINT, card.background).pack(fill="x", pady=(4, 0))

        line = tk.Frame(card.body, bg=card.background)
        line.pack(anchor="w", pady=(GAP, 0))
        leapp_button = OutlineButton(line, self.app, style="in_card",
                                     text=f"Clear {leapp.name} History",
                                     command=self.clear_leapp_history)
        leapp_button.pack(side="left")
        all_button = OutlineButton(line, self.app, style="in_card", text="Clear All History",
                                   command=self.clear_all_history)
        all_button.pack(side="left", padx=(BUTTON_GAP, 0))
        Caption(card.body, self.app, f"Settings are saved in {history.get_shared_directory()}",
                card.background).pack(fill="x", pady=(GAP, 0))
        return leapp_button, all_button

    def build_custom(self):
        """ The card for the command line's --custom_artifacts_path. Returns its widgets that
        change with the state of the folder. """
        card = Card(self, self.app, "CUSTOM ARTIFACTS")
        card.pack(fill="x", padx=MARGIN, pady=(GAP, 0))
        field = LabeledEntry(card.body, self.app, Field("Folder", self.custom_path, mono=True),
                             background=card.background)
        field.pack(fill="x", pady=(4, 0))
        field.entry.configure(disabledbackground=self.app.colors.input_bg,
                              disabledforeground=self.app.colors.text_secondary)
        field.entry.bind("<Return>",
                         lambda _event: self.control.apply_custom(self.custom_path.get()))

        recursive = ttk.Checkbutton(
            card.body, text=RECURSIVE_TEXT, style="Card.TCheckbutton",
            variable=self.custom_recursive,
            command=lambda: self.control.set_recursive(self.custom_recursive.get()))
        recursive.pack(anchor="w", pady=(GAP, 0))
        Caption(card.body, self.app, RECURSIVE_HINT, card.background).pack(fill="x", pady=(4, 0))

        line = tk.Frame(card.body, bg=card.background)
        line.pack(anchor="w", pady=(GAP, 0))
        buttons = []
        for text, command in (("Browse…", self.browse_custom),
                              ("Apply", lambda: self.control.apply_custom(self.custom_path.get())),
                              ("Clear", self.clear_custom)):
            button = OutlineButton(line, self.app, style="in_card", text=text, command=command)
            button.pack(side="left", padx=(BUTTON_GAP if buttons else 0, 0))
            buttons.append(button)

        status_line = tk.Frame(card.body, bg=card.background)
        status_line.pack(fill="x", pady=(GAP, 0))
        spinner = Spinner(status_line, card.background, self.app.colors.text_primary)
        status = Caption(status_line, self.app, "", card.background)
        status.pack(side="left", fill="x", expand=True)
        Caption(card.body, self.app, CUSTOM_HINT, card.background).pack(fill="x", pady=(4, 0))
        return SimpleNamespace(entry=field.entry, recursive=recursive, buttons=buttons,
                               spinner=spinner, status=status)

    def refresh_custom(self, applied=False):
        """ Show whether the artifacts are being loaded, and the custom artifacts applied. The
        field keeps what was typed, so that a folder that failed can be corrected, unless a folder
        has just been applied. """
        custom, control = self.custom, self.control
        artifacts = self.app.app_state.artifacts
        loading = control.loading is not None
        locked = control.custom_locked()
        browse, apply, clear = custom.buttons
        for button in (browse, apply):
            button.set_enabled(not loading and not locked)
        clear.set_enabled(not loading and not locked and bool(artifacts.custom_path))
        custom.entry.configure(state="disabled" if loading or locked else "normal")
        custom.recursive.state(["disabled" if loading or locked else "!disabled"])
        if loading:
            custom.spinner.pack(side="left", padx=(0, 8), before=custom.status)
            custom.spinner.start()
            custom.status.configure(text="Loading artifacts…")
        else:
            custom.spinner.stop()
            custom.spinner.pack_forget()
            if applied:
                self.custom_path.set(artifacts.custom_path)
            self.custom_recursive.set(control.recursive)
            custom.status.configure(text=locked or custom_status(artifacts))

    def browse_custom(self):
        """ Choose the folder, and apply it at once. """
        folder = filedialog.askdirectory(parent=self, title="Select the custom artifacts folder")
        if folder:
            self.custom_path.set(folder)
            self.control.apply_custom(folder)

    def clear_custom(self):
        """ Go back to the built-in artifacts only. """
        self.custom_path.set("")
        self.control.apply_custom("")

    def refresh_clear_buttons(self):
        """ A Clear button can be used only when there is something for it to clear. """
        leapp_button, all_button = self.clear_buttons
        leapp_button.set_enabled(history.has_single_leapp_history(leapp.name.lower()))
        all_button.set_enabled(history.has_history())

    def save_history_enabled(self):
        """ The check box has been clicked: the setting is saved at once. """
        history.set_history_enabled(self.history_enabled.get())

    def clear_leapp_history(self):
        """ Clear the paths shared by the LEAPPs and this LEAPP's recent runs, once confirmed. """
        if messagebox.askyesno(
                f"Clear {leapp.name} history",
                f"Clear shared recent input/output paths and {leapp.name} recent run entries?",
                parent=self):
            history.clear_single_leapp_history(leapp.name.lower())
            self.refresh_clear_buttons()

    def clear_all_history(self):
        """ Clear the whole history of the LEAPPs, once confirmed. """
        if messagebox.askyesno(
                "Clear all LEAPP history",
                "Clear all shared LEAPP history, including recent input and output paths?",
                parent=self):
            history.clear_history()
            self.refresh_clear_buttons()
