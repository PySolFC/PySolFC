#!/usr/bin/env python
# -*- mode: python; coding: utf-8; -*-
# ---------------------------------------------------------------------------##
#
# Copyright (C) 1998-2003 Markus Franz Xaver Johannes Oberhumer
# Copyright (C) 2003 Mt. Hood Playing Card Co.
# Copyright (C) 2005-2009 Skomoroh
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
# ---------------------------------------------------------------------------##

import os
import tkinter
from tkinter import filedialog

from pysollib.mfxutil import KwStruct
from pysollib.mygettext import _
from pysollib.ui.tktile.tkutil import bind

from ...tile.tkwidget import PysolButton


class AddlDataFoldersDialog:
    def _calcFrame(self):
        return self._calcToolkit().Frame

    def __init__(self, parent, title, app, **kw):
        kw = self.initKw(kw)
        super().__init__(parent, title, kw.resizable, kw.default)
        self.additional_data_folders = list(app.opt.additional_data_folders)
        top_frame, bottom_frame = self.createFrames(kw)

        frame = self._calcFrame()(top_frame)
        frame.pack(expand=True, fill='both', padx=10, pady=10)
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(1, weight=1)
        tkinter.Label(
            frame, text=_("Additional data folders:"), anchor='w').grid(
                row=0, column=0, columnspan=3, sticky='ew', pady=(0, 5))

        self.list = tkinter.Listbox(
            frame, exportselection=False, selectmode='browse',
            width=60, height=8)
        self.list.grid(row=1, column=0, sticky='nsew')
        vertical = tkinter.Scrollbar(
            frame, orient='vertical', command=self.list.yview)
        vertical.grid(row=1, column=1, sticky='ns')
        self.list.configure(yscrollcommand=vertical.set)
        for folder in self.additional_data_folders:
            self.list.insert('end', folder)

        buttons = tkinter.Frame(frame)
        buttons.grid(row=1, column=2, sticky='n', padx=(10, 0))
        self.addButton = PysolButton(
            buttons, text=_('Add...'), command=self.addFolder)
        self.addButton.pack(fill='x')
        self.removeButton = PysolButton(
            buttons, text=_('Remove'), command=self.removeFolder,
            state='disabled')
        self.removeButton.pack(fill='x', pady=(5, 0))
        bind(self.list, '<<ListboxSelect>>', self.updateSelection)
        tkinter.Label(
            frame, anchor='w',
            text=_("Data folder changes will take effect the next "
                   "time you restart the app.")).grid(
                row=4, column=0, columnspan=3, sticky='ew', pady=(5, 0))
        focus = self.createButtons(bottom_frame, kw)
        self.mainloop(focus, kw.timeout)

    def updateSelection(self, event=None):
        self.removeButton.configure(
            state='normal' if self.list.curselection() else 'disabled')

    def selectFolder(self, index):
        self.list.selection_clear(0, 'end')
        self.list.selection_set(index)
        self.list.activate(index)
        self.list.see(index)
        self.updateSelection()

    def addFolder(self):
        folder = filedialog.askdirectory(
            parent=self.top, title=_("Select data folder"), mustexist=True)
        if not folder:
            return
        folder = os.path.abspath(folder)
        key = os.path.normcase(folder)
        for index, existing in enumerate(self.list.get(0, 'end')):
            if os.path.normcase(os.path.abspath(existing)) == key:
                self.selectFolder(index)
                return
        self.list.insert('end', folder)
        self.selectFolder(self.list.size() - 1)

    def removeFolder(self):
        selection = self.list.curselection()
        if not selection:
            return
        index = selection[0]
        self.list.delete(index)
        if self.list.size():
            self.selectFolder(min(index, self.list.size() - 1))
        else:
            self.updateSelection()

    def mDone(self, button):
        if button == 0:
            self.additional_data_folders = list(self.list.get(0, 'end'))
        super().mDone(button)

    def initKw(self, kw):
        kw = KwStruct(kw, strings=(_("&OK"), _("&Cancel")), default=0,
                      padx=10, pady=10, resizable=True)
        return super().initKw(kw)
