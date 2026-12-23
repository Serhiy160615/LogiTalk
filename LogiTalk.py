from customtkinter import *

from socket import socket, AF_INET, SOCK_STREAM
import threading


class MainWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('400x300')
        self.minsize(300, 200)

        self.title("Logika чат")

        self.label = None
        self.entry = None

        self.username = 'Serhiy'
        self.sock = None

        self.is_show_menu = False
        self.menu_width = 30
        self.menu_min = 30
        self.menu_max = 200
        self.speed_animate_menu = 5
        self.anim_id = None

        self.menu_frame = CTkFrame(self, width=self.menu_width, corner_radius=0, fg_color="#f9f8f6")
        self.menu_frame.pack(side='left', fill='y')
        self.menu_frame.pack_propagate(False)

        self.btn = CTkButton(self.menu_frame, text='▶', width=30,
                             command=self.toggle_show_menu, fg_color="#010000")
        self.btn.pack(anchor='nw')

        self.main_area = CTkFrame(self, fg_color='transparent')
        self.main_area.pack(side='right', fill='both', expand=True)

        self.bottom_bar = CTkFrame(self.main_area, fg_color='transparent')
        self.bottom_bar.pack(side='bottom', fill='x', padx=5, pady=5)

        self.send_button = CTkButton(self.bottom_bar, text='>', width=50, height=40,
                                     command=self.send_message, fg_color="#6b6969")
        self.send_button.pack(side='right', padx=(5, 0))

        self.message_entry = CTkEntry(self.bottom_bar,
                                      placeholder_text='Введіть повідомлення:',
                                      height=40, border_color="#0c0c0c")
        self.message_entry.pack(side='left', fill='x', expand=True)
        #self.message_entry.bind('', lambda e: self.send_message())

        self.chat_field = CTkScrollableFrame(self.main_area, fg_color="#434342")
        self.chat_field.pack(side='top', fill='both', expand=True, padx=5, pady=(5, 0))

        self.add_message('Вітаю в LogiTalk чаті!')

        self.connect_to_server()

    def toggle_show_menu(self):
        if self.is_show_menu:
            self.is_show_menu = False
            self.btn.configure(text='▶')
            if self.entry:
                name = self.entry.get().strip()
                if name:
                    self.username = name
            if self.label:
                self.label.destroy()
                self.label = None
            if self.entry:
                self.entry.destroy()
                self.entry = None
        else:
            self.is_show_menu = True
            self.btn.configure(text='◀')
            self.label = CTkLabel(self.menu_frame, text='Імʼя', text_color="black")
            self.label.pack(pady=(30, 5))
            self.entry = CTkEntry(self.menu_frame, placeholder_text='Користувач', border_color="#5D5D5C")
            #self.entry.insert(0, self.username)
            self.entry.pack(padx=5)

        if self.anim_id:
            self.after_cancel(self.anim_id)
        self.show_menu()

    def show_menu(self):
        target = self.menu_max if self.is_show_menu else self.menu_min

        if self.menu_width < target:
            self.menu_width = min(self.menu_width + self.speed_animate_menu, target)
        elif self.menu_width > target:
            self.menu_width = max(self.menu_width - self.speed_animate_menu, target)

        self.menu_frame.configure(width=self.menu_width)

        if self.menu_width != target:
            self.anim_id = self.after(10, self.show_menu)
        else:
            self.anim_id = None

    def add_message(self, message):
        message_frame = CTkFrame(self.chat_field, fg_color="#f9f7f6")
        message_frame.pack(pady=5, anchor='w')

        wraplength_size = max(self.winfo_width() - self.menu_width - 60, 100)

        CTkLabel(message_frame, text=message,
                 wraplength=wraplength_size,
                 justify='left', text_color="black").pack(padx=10, pady=5)

    def connect_to_server(self):
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect(('2.tcp.eu.ngrok.io', 11810))
            self.sock.send(self.username.encode())
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception:
            self.sock = None
            self.add_message('Не вдалося підключитися до сервера')

    def send_message(self):
        message = self.message_entry.get().strip()
        if not message:
            return
        if not self.sock:
            self.add_message('Немає підключення до сервера')
            return
        try:
            data = f"TEXT@{self.username}@{message}\n"
            self.sock.sendall(data.encode())
            self.add_message(f"{self.username}: {message}")
            self.message_entry.delete(0, END)
        except Exception:
            self.add_message('Не вдалося надіслати повідомлення')

    def recv_message(self):
        buffer = ""
        while True:
            try:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buffer += chunk.decode()
                while "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    self.handle_line(line.strip())
            except Exception:
                break
        self.sock.close()

    def handle_line(self, line):
        if not line:
            return
        parts = line.split("@", 2)
        msg_type = parts[0]

        if msg_type == "TEXT" and len(parts) >= 3:
            author = parts[1]
            message = parts[2]
            self.add_message(f"{author}: {message}")
        else:
            self.add_message(line)


win = MainWindow()
win.mainloop()
