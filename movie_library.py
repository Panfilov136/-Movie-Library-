import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "movies.json"

class MovieLibrary:
    def __init__(self, root):
        self.root = root
        self.root.title("Movie Library - Личная кинотека")
        self.root.geometry("750x500")
        self.root.resizable(True, True)

        self.movies = []
        self.load_data()

        # Поля ввода
        input_frame = tk.LabelFrame(root, text="Информация о фильме", padx=10, pady=10)
        input_frame.pack(pady=10, padx=10, fill=tk.X)

        tk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="e", padx=5, pady=5)
        self.title_entry = tk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Жанр:").grid(row=1, column=0, sticky="e", padx=5, pady=5)
        self.genre_entry = tk.Entry(input_frame, width=30)
        self.genre_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Год выпуска:").grid(row=2, column=0, sticky="e", padx=5, pady=5)
        self.year_entry = tk.Entry(input_frame, width=30)
        self.year_entry.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(input_frame, text="Рейтинг (0-10):").grid(row=3, column=0, sticky="e", padx=5, pady=5)
        self.rating_entry = tk.Entry(input_frame, width=30)
        self.rating_entry.grid(row=3, column=1, padx=5, pady=5)

        btn_frame = tk.Frame(input_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        tk.Button(btn_frame, text="➕ Добавить фильм", command=self.add_movie, bg="#d4e6f1").pack()

        # Фильтры
        filter_frame = tk.LabelFrame(root, text="Фильтрация", padx=10, pady=10)
        filter_frame.pack(pady=5, padx=10, fill=tk.X)

        tk.Label(filter_frame, text="Фильтр по жанру:").grid(row=0, column=0, padx=5, pady=5)
        self.genre_filter = tk.Entry(filter_frame, width=20)
        self.genre_filter.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(filter_frame, text="Фильтр по году:").grid(row=1, column=0, padx=5, pady=5)
        self.year_filter = tk.Entry(filter_frame, width=20)
        self.year_filter.grid(row=1, column=1, padx=5, pady=5)

        tk.Button(filter_frame, text="🔍 Применить фильтр", command=self.apply_filter).grid(row=2, column=0, columnspan=2, pady=5)
        tk.Button(filter_frame, text="❌ Сбросить фильтр", command=self.reset_filter).grid(row=3, column=0, columnspan=2, pady=5)

        # Таблица с фильмами
        table_frame = tk.Frame(root)
        table_frame.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)

        scroll_y = tk.Scrollbar(table_frame)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        self.tree = ttk.Treeview(table_frame, columns=("title", "genre", "year", "rating"), 
                                  yscrollcommand=scroll_y.set, show="headings")
        scroll_y.config(command=self.tree.yview)

        self.tree.heading("title", text="Название")
        self.tree.heading("genre", text="Жанр")
        self.tree.heading("year", text="Год")
        self.tree.heading("rating", text="Рейтинг")

        self.tree.column("title", width=200)
        self.tree.column("genre", width=120)
        self.tree.column("year", width=80, anchor="center")
        self.tree.column("rating", width=80, anchor="center")

        self.tree.pack(fill=tk.BOTH, expand=True)

        self.refresh_table()
        self.root.protocol("WM_DELETE_WINDOW", self.save_and_exit)

    def validate_movie(self, title, genre, year_str, rating_str):
        if not title or not genre:
            messagebox.showwarning("Ошибка", "Название и жанр не могут быть пустыми!")
            return False
        try:
            year = int(year_str)
            if year < 1888 or year > 2026:
                messagebox.showwarning("Ошибка", "Год должен быть между 1888 и 2026!")
                return False
        except ValueError:
            messagebox.showwarning("Ошибка", "Год должен быть целым числом!")
            return False

        try:
            rating = float(rating_str)
            if rating < 0 or rating > 10:
                messagebox.showwarning("Ошибка", "Рейтинг должен быть от 0 до 10!")
                return False
        except ValueError:
            messagebox.showwarning("Ошибка", "Рейтинг должен быть числом!")
            return False
        return True

    def add_movie(self):
        title = self.title_entry.get().strip()
        genre = self.genre_entry.get().strip()
        year = self.year_entry.get().strip()
        rating = self.rating_entry.get().strip()

        if self.validate_movie(title, genre, year, rating):
            self.movies.append({
                "title": title,
                "genre": genre,
                "year": int(year),
                "rating": float(rating)
            })
            self.clear_entries()
            self.refresh_table()

    def clear_entries(self):
        self.title_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.rating_entry.delete(0, tk.END)

    def refresh_table(self, filtered_movies=None):
        for row in self.tree.get_children():
            self.tree.delete(row)

        movies_to_show = filtered_movies if filtered_movies is not None else self.movies
        for movie in movies_to_show:
            self.tree.insert("", tk.END, values=(
                movie["title"], movie["genre"], movie["year"], movie["rating"]
            ))

    def apply_filter(self):
        genre_filter = self.genre_filter.get().strip().lower()
        year_filter = self.year_filter.get().strip()

        filtered = self.movies[:]
        if genre_filter:
            filtered = [m for m in filtered if genre_filter in m["genre"].lower()]
        if year_filter:
            try:
                year_int = int(year_filter)
                filtered = [m for m in filtered if m["year"] == year_int]
            except ValueError:
                messagebox.showwarning("Ошибка", "Год фильтрации должен быть числом!")

        self.refresh_table(filtered)
        if not filtered:
            messagebox.showinfo("Результат", "Фильмы не найдены")

    def reset_filter(self):
        self.genre_filter.delete(0, tk.END)
        self.year_filter.delete(0, tk.END)
        self.refresh_table()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.movies = json.load(f)
            except:
                self.movies = []
        else:
            self.movies = []

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=2)

    def save_and_exit(self):
        self.save_data()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieLibrary(root)
    root.mainloop()
