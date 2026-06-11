#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NSMBW Mod Loader - tkinter interface to manage mods
Dark mode avec intérieur blanc et contrasté
"""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import json
import os
import subprocess
import sys
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Optional
import xml.etree.ElementTree as ET


# Couleurs du thème
COLORS = {
    "bg_main": "#0d1117",      # Noir très foncé
    "bg_light": "#161b22",     # Gris très foncé
    "bg_content": "#f6f8fa",   # Blanc cassé (contenu)
    "text_dark": "#0d1117",    # Texte foncé sur fond clair
    "text_light": "#e0e6ed",   # Texte clair sur fond foncé
    "accent": "#1f6feb",       # Bleu
    "border": "#30363d",       # Gris bordure
}

# ---------------------------------------------------------------------------
# Translations
# ---------------------------------------------------------------------------

TRANSLATIONS = {
    "en": {
        # Window / general
        "app_title": "NSMBW Mod Loader",
        "tab_mods": "Mods",
        "tab_settings": "Settings",

        # Toolbar
        "btn_refresh": "🔄 Refresh",
        "btn_debug": "🔍 Debug JSON",
        "hint_place_xml": "Place your .xml files in  mods/riivolution/",

        # Treeview columns
        "col_name": "Name",
        "col_xml": "XML File",

        # Settings tab labels / frames
        "frame_dolphin": "Dolphin Emulator",
        "lbl_dolphin_exe": "Dolphin.exe path:",
        "frame_rom": "ROM",
        "lbl_rom": "ROM path:",
        "frame_mods_dir": "Mods Folder",
        "lbl_mods_dir": "mods/ folder:",
        "frame_dolphin_dir": "Dolphin Folder",
        "lbl_dolphin_dir": "Dolphin folder:",
        "hint_dolphin_dir": "E.g.: E:\\Dolphin+NSMBW Mod\\dolphin-2409-x64\\Dolphin-x64  (leave empty = auto-detect)",
        "hint_structure": "Expected structure:  <mods folder>/riivolution/<patch>.xml",
        "btn_browse": "Browse...",

        # Bottom buttons
        "btn_save": "💾 Save",
        "btn_play": "▶️ Save & Play",

        # Dialogs - browse
        "dlg_select_dolphin": "Select Dolphin.exe",
        "dlg_select_rom": "Select a ROM",
        "dlg_select_mods_folder": "Select the mods/ folder",
        "dlg_select_dolphin_dir": "Select your Dolphin folder (e.g.: Dolphin-x64)",
        "ft_dolphin": "Dolphin Emulator",
        "ft_rom_wii": "Wii ROM files",
        "ft_iso": "ISO files",
        "ft_wbfs": "WBFS files",
        "ft_all": "All files",

        # Messages
        "msg_saved_title": "Success",
        "msg_saved_body": "Configuration saved!",
        "msg_save_err_title": "Error",
        "msg_save_err_body": "Error while saving!",
        "msg_dolphin_err": "Invalid Dolphin path!",
        "msg_rom_err": "Invalid ROM path!",
        "msg_json_err_title": "Error",
        "msg_json_err_body": "Could not create JSON:\n{}",
        "msg_launch_ok_title": "Success",
        "msg_launch_ok_mods": "Dolphin launched with:\n{}",
        "msg_launch_ok_nomod": "Dolphin launched without any mod.",
        "msg_launch_err_title": "Error",
        "msg_launch_err_body": "Launch error: {}",

        # Debug window
        "dbg_title": "Debug — nsmbw_launch.json",
        "dbg_dolphin_dir": "Dolphin folder:\n{}\n\n",
        "dbg_json_content": "Contents of nsmbw_launch.json:\n{}",
        "dbg_no_json": "No JSON generated yet.",
        "btn_close": "Close",

        # No mods placeholder
        "no_mods_found": "No mods found",
        "no_mods_hint": "Place .xml files in {}",

        # Language button
        "btn_language": "🌐 Français",
    },
    "fr": {
        # Window / general
        "app_title": "NSMBW Mod Loader",
        "tab_mods": "Mods",
        "tab_settings": "Paramètres",

        # Toolbar
        "btn_refresh": "🔄 Actualiser",
        "btn_debug": "🔍 Debug JSON",
        "hint_place_xml": "Placez vos .xml dans  mods/riivolution/",

        # Treeview columns
        "col_name": "Nom",
        "col_xml": "Fichier XML",

        # Settings tab labels / frames
        "frame_dolphin": "Dolphin Emulator",
        "lbl_dolphin_exe": "Chemin Dolphin.exe:",
        "frame_rom": "ROM",
        "lbl_rom": "Chemin ROM:",
        "frame_mods_dir": "Dossier Mods",
        "lbl_mods_dir": "Dossier mods/:",
        "frame_dolphin_dir": "Dossier Dolphin",
        "lbl_dolphin_dir": "Dossier Dolphin:",
        "hint_dolphin_dir": "Ex : E:\\Dolphin+NSMBW Mod\\dolphin-2409-x64\\Dolphin-x64  (laisser vide = détection auto)",
        "hint_structure": "Structure attendue :  <dossier mods>/riivolution/<patch>.xml",
        "btn_browse": "Parcourir...",

        # Bottom buttons
        "btn_save": "💾 Enregistrer",
        "btn_play": "▶️ Enregistrer et Jouer",

        # Dialogs - browse
        "dlg_select_dolphin": "Sélectionnez Dolphin.exe",
        "dlg_select_rom": "Sélectionnez une ROM",
        "dlg_select_mods_folder": "Sélectionnez le dossier mods/",
        "dlg_select_dolphin_dir": "Sélectionnez votre dossier Dolphin (ex: Dolphin-x64)",
        "ft_dolphin": "Dolphin Emulator",
        "ft_rom_wii": "Fichiers ROM Wii",
        "ft_iso": "ISO files",
        "ft_wbfs": "WBFS files",
        "ft_all": "Tous les fichiers",

        # Messages
        "msg_saved_title": "Succès",
        "msg_saved_body": "Configuration sauvegardée!",
        "msg_save_err_title": "Erreur",
        "msg_save_err_body": "Erreur lors de la sauvegarde!",
        "msg_dolphin_err": "Chemin Dolphin invalide!",
        "msg_rom_err": "Chemin ROM invalide!",
        "msg_json_err_title": "Erreur",
        "msg_json_err_body": "Impossible de créer le JSON :\n{}",
        "msg_launch_ok_title": "Succès",
        "msg_launch_ok_mods": "Dolphin lancé avec :\n{}",
        "msg_launch_ok_nomod": "Dolphin lancé sans mod.",
        "msg_launch_err_title": "Erreur",
        "msg_launch_err_body": "Erreur au lancement : {}",

        # Debug window
        "dbg_title": "Debug — nsmbw_launch.json",
        "dbg_dolphin_dir": "Dossier Dolphin :\n{}\n\n",
        "dbg_json_content": "Contenu de nsmbw_launch.json :\n{}",
        "dbg_no_json": "Aucun JSON généré pour l'instant.",
        "btn_close": "Fermer",

        # No mods placeholder
        "no_mods_found": "Aucun mod trouvé",
        "no_mods_hint": "Placez des .xml dans {}",

        # Language button
        "btn_language": "🌐 English",
    },
}


@dataclass
class ModInfo:
    """Represents a Riivolution patch (an XML file in mods/riivolution/)"""
    name: str
    version: str
    creator: str
    xml_path: str
    xml_filename: str


class ConfigManager:
    def __init__(self, config_path: str = "config.json"):
        self.config_path = config_path
        self.config = self.load_config()

    def load_config(self) -> dict:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Config read error: {e}")
        return self._default_config()

    def _default_config(self) -> dict:
        return {
            "dolphin_path": "",
            "rom_path": "",
            "mods_folder": "mods",
            "selected_mods": [],
            "language": "en",
        }

    def save_config(self):
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Config save error: {e}")
            return False

    def get(self, key, default=""):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value


class ModManager:
    """Scans mods/riivolution/*.xml and exposes each XML as a mod"""

    def __init__(self, mods_folder: str = "mods"):
        self.mods_folder = mods_folder
        self.riivolution_folder = os.path.join(mods_folder, "riivolution")
        self._ensure_folders()

    def _ensure_folders(self):
        os.makedirs(self.riivolution_folder, exist_ok=True)

    def scan_mods(self) -> List[ModInfo]:
        mods = []
        if not os.path.isdir(self.riivolution_folder):
            return mods

        for filename in sorted(os.listdir(self.riivolution_folder)):
            if not filename.lower().endswith(".xml"):
                continue

            xml_path = os.path.join(self.riivolution_folder, filename)
            name, version, creator = self._parse_xml_info(xml_path, filename)

            mods.append(ModInfo(
                name=name,
                version=version,
                creator=creator,
                xml_path=os.path.abspath(xml_path),
                xml_filename=filename
            ))

        return mods

    def _parse_xml_info(self, xml_path: str, fallback_name: str):
        """Try to read name/version/author from the Riivolution XML"""
        name = os.path.splitext(fallback_name)[0]
        version = ""
        creator = ""
        try:
            tree = ET.parse(xml_path)
            root = tree.getroot()
            name = root.get("title") or root.get("name") or name
            version = root.get("version") or root.get("version") or ""
            id_tag = root.find("id")
            if id_tag is not None:
                creator = id_tag.get("developer") or id_tag.get("author") or ""
        except Exception:
            pass
        return name, version, creator


class NSMBWModLoader(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("NSMBW Mod Loader")
        self.geometry("1000x700")
        self.resizable(True, True)

        self.config_manager = ConfigManager()
        self.mods_folder = self.config_manager.get("mods_folder", "mods")
        self.mod_manager = ModManager(self.mods_folder)
        self.mods: List[ModInfo] = []
        self.mod_vars = {}
        self._lang = self.config_manager.get("language", "en")

        self.configure(bg=COLORS["bg_main"])
        self._setup_styles()

        self.create_widgets()
        self.load_config_values()
        self.populate_mods_tree()

    def _setup_styles(self):
        """Configure les styles ttk pour dark mode avec contenu blanc"""
        style = ttk.Style()
        style.theme_use('clam')

        # Treeview avec fond blanc et texte foncé
        style.configure('Treeview',
            background=COLORS["bg_content"],
            foreground=COLORS["text_dark"],
            fieldbackground=COLORS["bg_content"],
            borderwidth=0,
            relief="flat"
        )
        style.configure('Treeview.Heading',
            background=COLORS["bg_light"],
            foreground=COLORS["text_light"],
            borderwidth=1,
            relief="solid"
        )
        style.map('Treeview',
            background=[('selected', COLORS["accent"])],
            foreground=[('selected', 'white')]
        )

        # Notebook (onglets)
        style.configure('TNotebook',
            background=COLORS["bg_main"],
            borderwidth=0
        )
        style.configure('TNotebook.Tab',
            background=COLORS["bg_light"],
            foreground=COLORS["text_light"],
            padding=[20, 10],
            borderwidth=0
        )
        style.map('TNotebook.Tab',
            background=[('selected', COLORS["accent"])],
            foreground=[('selected', 'white')]
        )

        # Frames
        style.configure('TFrame',
            background=COLORS["bg_main"]
        )

        # Labels
        style.configure('TLabel',
            background=COLORS["bg_main"],
            foreground=COLORS["text_light"]
        )

    def t(self, key: str) -> str:
        """Traduction"""
        return TRANSLATIONS.get(self._lang, {}).get(key, key)

    def create_widgets(self):
        # Header
        header = tk.Frame(self, bg=COLORS["bg_light"], height=70)
        header.pack(fill=tk.X, padx=0, pady=0)
        header.pack_propagate(False)

        title_frame = tk.Frame(header, bg=COLORS["bg_light"])
        title_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=20, pady=15)

        tk.Label(
            title_frame,
            text=self.t("app_title"),
            font=("Arial", 18, "bold"),
            bg=COLORS["bg_light"],
            fg=COLORS["accent"]
        ).pack(side=tk.LEFT)

        lang_btn = tk.Button(
            header,
            text=self.t("btn_language"),
            command=self.toggle_language,
            bg=COLORS["bg_light"],
            fg=COLORS["text_light"],
            relief=tk.FLAT,
            padx=15,
            pady=10,
            cursor="hand2"
        )
        lang_btn.pack(side=tk.RIGHT, padx=20, pady=15)

        # Main content
        main_frame = tk.Frame(self, bg=COLORS["bg_main"])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)

        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.create_mods_tab()
        self.create_settings_tab()

        # Bottom buttons
        bottom_frame = tk.Frame(main_frame, bg=COLORS["bg_light"], height=80)
        bottom_frame.pack(fill=tk.X, padx=0, pady=0)
        bottom_frame.pack_propagate(False)

        btn_frame = tk.Frame(bottom_frame, bg=COLORS["bg_light"])
        btn_frame.pack(pady=15)

        tk.Button(
            btn_frame,
            text=self.t("btn_save"),
            command=self.save_config,
            bg=COLORS["bg_light"],
            fg="white",
            padx=20,
            pady=10,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame,
            text=self.t("btn_play"),
            command=self.save_and_play,
            bg=COLORS["accent"],
            fg="white",
            padx=20,
            pady=10,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)

    def create_mods_tab(self):
        mods_frame = ttk.Frame(self.notebook)
        self.notebook.add(mods_frame, text=self.t("tab_mods"))

        # Toolbar
        toolbar = tk.Frame(mods_frame, bg=COLORS["bg_light"])
        toolbar.pack(fill=tk.X, padx=10, pady=10)

        tk.Button(toolbar, text=self.t("btn_refresh"), command=self.refresh_mods,
                  bg=COLORS["accent"], fg="white", padx=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=2)

        tk.Button(toolbar, text=self.t("btn_debug"), command=self.show_install_status,
                  bg=COLORS["bg_main"], fg=COLORS["text_light"], padx=10, relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT, padx=2)

        tk.Label(toolbar,
                 text=self.t("hint_place_xml"),
                 bg=COLORS["bg_light"], fg=COLORS["text_light"], font=("Arial", 9)
                 ).pack(side=tk.LEFT, padx=10)

        # Treeview
        tree_frame = tk.Frame(mods_frame, bg=COLORS["bg_main"])
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scroll_y = ttk.Scrollbar(tree_frame)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        columns = (self.t("col_name"), self.t("col_xml"))
        self.mods_tree = ttk.Treeview(
            tree_frame, columns=columns, height=15,
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set
        )
        scroll_y.config(command=self.mods_tree.yview)
        scroll_x.config(command=self.mods_tree.xview)

        self.mods_tree.column("#0", width=30, minwidth=30)
        self.mods_tree.column(self.t("col_name"), width=300, minwidth=150)
        self.mods_tree.column(self.t("col_xml"), width=300, minwidth=150)

        self.mods_tree.heading("#0", text="✓")
        self.mods_tree.heading(self.t("col_name"), text=self.t("col_name"))
        self.mods_tree.heading(self.t("col_xml"), text=self.t("col_xml"))

        self.mods_tree.pack(fill=tk.BOTH, expand=True)
        self.mods_tree.bind("<Button-1>", self.on_tree_click)

    def create_settings_tab(self):
        settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(settings_frame, text=self.t("tab_settings"))

        # Canvas + scrollbar pour défilement
        canvas = tk.Canvas(settings_frame, bg=COLORS["bg_main"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(settings_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS["bg_main"])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Sections
        self._create_settings_section(scrollable_frame, self.t("frame_dolphin"), self.t("lbl_dolphin_exe"), "dolphin_path")
        self._create_settings_section(scrollable_frame, self.t("frame_rom"), self.t("lbl_rom"), "rom_path")
        self._create_settings_section(scrollable_frame, self.t("frame_mods_dir"), self.t("lbl_mods_dir"), "mods_folder")
        self._create_settings_section(scrollable_frame, self.t("frame_dolphin_dir"), self.t("lbl_dolphin_dir"), "dolphin_dir")

        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")

    def _create_settings_section(self, parent, frame_title, label_text, var_name):
        """Crée une section de paramètres avec cadre blanc"""
        frame = tk.Frame(parent, bg=COLORS["bg_content"], relief=tk.FLAT, bd=0)
        frame.pack(fill=tk.X, padx=5, pady=8)

        # Titre du cadre
        title = tk.Label(frame, text=frame_title, font=("Arial", 11, "bold"),
                        bg=COLORS["bg_content"], fg=COLORS["text_dark"])
        title.pack(anchor="w", padx=15, pady=(10, 5))

        # Contenu
        content = tk.Frame(frame, bg=COLORS["bg_content"])
        content.pack(fill=tk.X, padx=15, pady=(0, 10))

        label = tk.Label(content, text=label_text, bg=COLORS["bg_content"], fg=COLORS["text_dark"])
        label.pack(anchor="w")

        var = tk.StringVar()
        if var_name == "dolphin_path":
            self.dolphin_path_var = var
            browse_cmd = self.browse_dolphin
        elif var_name == "rom_path":
            self.rom_path_var = var
            browse_cmd = self.browse_rom
        elif var_name == "mods_folder":
            self.mods_folder_var = var
            browse_cmd = self.browse_mods_folder
        else:
            self.dolphin_dir_var = var
            browse_cmd = self.browse_dolphin_dir

        entry_frame = tk.Frame(content, bg=COLORS["bg_content"])
        entry_frame.pack(fill=tk.X, pady=5)

        entry = tk.Entry(entry_frame, textvariable=var, bg="white", fg=COLORS["text_dark"],
                        relief=tk.SOLID, bd=1, font=("Arial", 9))
        entry.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        tk.Button(entry_frame, text=self.t("btn_browse"), command=browse_cmd,
                 bg=COLORS["bg_light"], fg=COLORS["text_light"], relief=tk.FLAT, cursor="hand2").pack(side=tk.LEFT)

    def populate_mods_tree(self):
        for item in self.mods_tree.get_children():
            self.mods_tree.delete(item)

        self.mods = self.mod_manager.scan_mods()
        self.mod_vars.clear()

        if not self.mods:
            self.mods_tree.insert("", "end", values=(self.t("no_mods_found"),))
            return

        for mod in self.mods:
            var = tk.BooleanVar()
            self.mod_vars[mod.xml_filename] = var
            text = ""
            self.mods_tree.insert("", "end", text=text, values=(mod.name, mod.xml_filename))

    def on_tree_click(self, event):
        item = self.mods_tree.identify_row(event.y)
        if not item:
            return
        values = self.mods_tree.item(item, "values")
        if not values:
            return
        xml_filename = values[1]
        if xml_filename not in self.mod_vars:
            return
        current = self.mod_vars[xml_filename].get()
        self.mod_vars[xml_filename].set(not current)
        self.mods_tree.item(item, text="✓" if not current else "")

    def refresh_mods(self):
        folder = self.mods_folder_var.get() or "mods"
        self.mod_manager = ModManager(folder)
        self.populate_mods_tree()

    def browse_dolphin(self):
        path = filedialog.askopenfilename(
            title=self.t("dlg_select_dolphin"),
            filetypes=[(self.t("ft_dolphin"), "Dolphin.exe"), (self.t("ft_all"), "*.*")]
        )
        if path:
            self.dolphin_path_var.set(path)

    def browse_rom(self):
        path = filedialog.askopenfilename(
            title=self.t("dlg_select_rom"),
            filetypes=[
                (self.t("ft_rom_wii"), "*.iso *.wbfs"),
                (self.t("ft_iso"), "*.iso"),
                (self.t("ft_wbfs"), "*.wbfs"),
                (self.t("ft_all"), "*.*")
            ]
        )
        if path:
            self.rom_path_var.set(path)

    def browse_mods_folder(self):
        folder = filedialog.askdirectory(title=self.t("dlg_select_mods_folder"))
        if folder:
            self.mods_folder_var.set(folder)
            self.mod_manager = ModManager(folder)
            self.populate_mods_tree()

    def browse_dolphin_dir(self):
        folder = filedialog.askdirectory(title=self.t("dlg_select_dolphin_dir"))
        if folder:
            self.dolphin_dir_var.set(folder)

    def load_config_values(self):
        self.dolphin_path_var.set(self.config_manager.get("dolphin_path"))
        self.rom_path_var.set(self.config_manager.get("rom_path"))
        self.mods_folder_var.set(self.config_manager.get("mods_folder", "mods"))
        self.dolphin_dir_var.set(self.config_manager.get("dolphin_dir", ""))

    def save_config(self):
        selected = [fn for fn, var in self.mod_vars.items() if var.get()]
        self.config_manager.set("dolphin_path", self.dolphin_path_var.get())
        self.config_manager.set("rom_path", self.rom_path_var.get())
        self.config_manager.set("mods_folder", self.mods_folder_var.get() or "mods")
        self.config_manager.set("dolphin_dir", self.dolphin_dir_var.get())
        self.config_manager.set("selected_mods", selected)
        self.config_manager.set("language", self._lang)

        if self.config_manager.save_config():
            messagebox.showinfo(self.t("msg_saved_title"), self.t("msg_saved_body"))
        else:
            messagebox.showerror(self.t("msg_save_err_title"), self.t("msg_save_err_body"))

    def toggle_language(self):
        self._lang = "fr" if self._lang == "en" else "en"
        self.save_config()
        self.destroy()
        app = NSMBWModLoader()
        app.mainloop()

    def _get_dolphin_riivolution_dir(self) -> str:
        """Detects the correct Load/Riivolution folder"""
        custom = self.dolphin_dir_var.get().strip()
        if custom and os.path.isdir(custom):
            return os.path.join(custom, "Load", "Riivolution")

        dolphin_exe = self.dolphin_path_var.get().strip()
        if dolphin_exe and os.path.exists(dolphin_exe):
            dolphin_dir = os.path.dirname(dolphin_exe)
            if (os.path.exists(os.path.join(dolphin_dir, "portable.txt"))
                    or os.path.isdir(os.path.join(dolphin_dir, "User"))):
                return os.path.join(dolphin_dir, "User", "Load", "Riivolution")

        appdata   = os.environ.get("APPDATA", "")
        documents = os.path.join(os.path.expanduser("~"), "Documents")
        candidates = [
            os.path.join(appdata,   "Dolphin Emulator", "Load", "Riivolution"),
            os.path.join(documents, "Dolphin Emulator", "Load", "Riivolution"),
        ]
        for path in candidates:
            if os.path.isdir(path):
                return path
        return candidates[0]

    @staticmethod
    def _fwd(path: str) -> str:
        """Forward slashes for Dolphin JSON"""
        return path.replace("\\", "/")

    def _build_and_save_descriptor(self, rom_path: str, mods_root: str, active_mods) -> str:
        patches = []
        for mod in active_mods:
            patches.append({
                "root": self._fwd(mods_root),
                "xml":  self._fwd(mod.xml_path),
                "options": []
            })

        descriptor = {
            "type": "dolphin-game-mod-descriptor",
            "version": 1,
            "base-file": self._fwd(rom_path),
            "riivolution": {"patches": patches}
        }

        dolphin_dir = os.path.dirname(self.dolphin_path_var.get())
        json_path = os.path.join(dolphin_dir, "nsmbw_launch.json")
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(descriptor, f, indent=2, ensure_ascii=False)

        print(f"[JSON] Written to: {json_path}")
        print(json.dumps(descriptor, indent=2, ensure_ascii=False))
        return json_path

    def show_install_status(self):
        """Shows the Dolphin folder path and current JSON content"""
        dolphin_dir = os.path.dirname(self.dolphin_path_var.get())
        json_path = os.path.join(dolphin_dir, "nsmbw_launch.json")
        info = f"Dolphin folder:\n{dolphin_dir}\n\n"
        if os.path.exists(json_path):
            with open(json_path, "r", encoding="utf-8") as f:
                info += f"Contents of nsmbw_launch.json:\n{f.read()}"
        else:
            info += "No JSON generated yet."

        win = tk.Toplevel(self)
        win.title(self.t("dbg_title"))
        win.geometry("700x400")
        win.configure(bg=COLORS["bg_main"])
        
        txt = tk.Text(win, font=("Courier", 9), wrap=tk.NONE, 
                     bg=COLORS["bg_content"], fg=COLORS["text_dark"],
                     relief=tk.SOLID, bd=1)
        txt.insert("1.0", info)
        txt.config(state=tk.DISABLED)
        txt.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        tk.Button(win, text=self.t("btn_close"), command=win.destroy,
                 bg=COLORS["accent"], fg="white", relief=tk.FLAT, cursor="hand2").pack(pady=5)

    def save_and_play(self):
        dolphin_path = self.dolphin_path_var.get()
        rom_path     = self.rom_path_var.get()

        if not dolphin_path or not os.path.exists(dolphin_path):
            messagebox.showerror(self.t("msg_save_err_title"), self.t("msg_dolphin_err"))
            return
        if not rom_path or not os.path.exists(rom_path):
            messagebox.showerror(self.t("msg_save_err_title"), self.t("msg_rom_err"))
            return

        self.save_config()

        active_mods = [m for m in self.mods if self.mod_vars.get(m.xml_filename, tk.BooleanVar()).get()]
        mods_root   = os.path.abspath(self.mods_folder_var.get() or "mods")

        if active_mods:
            try:
                json_path = self._build_and_save_descriptor(rom_path, mods_root, active_mods)
            except Exception as e:
                messagebox.showerror(
                    self.t("msg_json_err_title"),
                    self.t("msg_json_err_body").format(e)
                )
                return
            cmd = [dolphin_path, "--exec", json_path]
            names = ", ".join(m.name for m in active_mods)
        else:
            cmd = [dolphin_path, "--exec", rom_path]
            names = None

        print(f"[LAUNCH] {cmd}")

        try:
            subprocess.Popen(cmd)
            if names:
                messagebox.showinfo(
                    self.t("msg_launch_ok_title"),
                    self.t("msg_launch_ok_mods").format(names)
                )
            else:
                messagebox.showinfo(
                    self.t("msg_launch_ok_title"),
                    self.t("msg_launch_ok_nomod")
                )
        except Exception as e:
            messagebox.showerror(
                self.t("msg_launch_err_title"),
                self.t("msg_launch_err_body").format(e)
            )


def main():
    app = NSMBWModLoader()
    app.mainloop()


if __name__ == "__main__":
    main()
