"""
Dialog management using Tkinter for user input.
"""

import tkinter as tk
from tkinter import simpledialog, messagebox
from typing import Optional


class DialogManager:
    """Manages Tkinter dialogs for user input."""
    
    def __init__(self):
        """Initialize the dialog manager with a hidden root window."""
        self.root = tk.Tk()
        self.root.withdraw()  # Hide the main window
        
    def ask_string(self, title: str, prompt: str) -> Optional[str]:
        """
        Show a dialog to get string input from user.
        
        Args:
            title: Dialog title
            prompt: Prompt message
            
        Returns:
            User input string, or None if cancelled
        """
        return simpledialog.askstring(title, prompt)
        
    def ask_float(self, title: str, prompt: str) -> Optional[float]:
        """
        Show a dialog to get float input from user.
        
        Args:
            title: Dialog title
            prompt: Prompt message
            
        Returns:
            User input float, or None if cancelled
        """
        return simpledialog.askfloat(title, prompt)
        
    def show_info(self, title: str, message: str):
        """
        Show an information message box.
        
        Args:
            title: Dialog title
            message: Message to display
        """
        messagebox.showinfo(title, message)
        
    def show_warning(self, title: str, message: str):
        """
        Show a warning message box.
        
        Args:
            title: Dialog title
            message: Warning message
        """
        messagebox.showwarning(title, message)
        
    def show_error(self, title: str, message: str):
        """
        Show an error message box.
        
        Args:
            title: Dialog title
            message: Error message
        """
        messagebox.showerror(title, message)
        
    def ask_yes_no(self, title: str, message: str) -> bool:
        """
        Show a yes/no question dialog.
        
        Args:
            title: Dialog title
            message: Question message
            
        Returns:
            True if user clicked Yes, False otherwise
        """
        return messagebox.askyesno(title, message)
