import tkinter as tk
from tkinter import messagebox, ttk

def to_signed(val):
    return val - 16 if val & 0b1000 else val

def to_unsigned(val):
    return val & 0b1111

def number_to_bits(num):
    return [int(b) for b in format(num & 0b1111, "04b")]

def bits_to_int(bits):
    return int("".join(map(str, bits)), 2)

def number_to_binary(num):
    return format(num & 0b1111, "04b")

class DivisionVisualizer:
    def __init__(self, root):
        self.root = root
        self.root.title("✨ Non-Restoring Division Visualizer ✨")
        self.root.configure(bg="#e8f4fc")
        self.bit_size = 40

        self.dividend = 0
        self.divisor = 0
        self.A = 0
        self.Q = 0
        self.M = 0
        self.steps = []
        self.step_descriptions = []
        self.current_step = 0
        self.animating = False
        self.auto_playing = False

        tk.Label(
            root, text="⚡ Non-Restoring Division (Step-by-Step) ⚡",
            font=("Arial", 18, "bold"), bg="#4a90e2", fg="white", pady=8
        ).pack(fill="x")

        input_frame = tk.Frame(root, bg="#f0f8ff", bd=2, relief="ridge", padx=10, pady=6)
        input_frame.pack(pady=8, padx=10, fill="x")

        tk.Label(input_frame, text="Dividend (0-15):", bg="#f0f8ff", font=("Arial", 11, "bold")).grid(row=0, column=0, sticky="w")
        self.dividend_entry = tk.Entry(input_frame, width=6, font=("Courier", 12))
        self.dividend_entry.grid(row=0, column=1, padx=5)
        self.dividend_entry.insert(0, "13")

        tk.Label(input_frame, text="Divisor (1-15):", bg="#f0f8ff", font=("Arial", 11, "bold")).grid(row=1, column=0, sticky="w")
        self.divisor_entry = tk.Entry(input_frame, width=6, font=("Courier", 12))
        self.divisor_entry.grid(row=1, column=1, padx=5)
        self.divisor_entry.insert(0, "3")

        tk.Button(
            input_frame, text="▶ Start", command=self.start_division,
            bg="#28a745", fg="white", font=("Arial", 11, "bold"), width=12
        ).grid(row=0, column=2, rowspan=2, padx=15)

        self.canvas = tk.Canvas(root, width=700, height=220, bg="white", highlightthickness=2, highlightbackground="#4a90e2")
        self.canvas.pack(pady=8, padx=10)

        self.bit_labels = {"A": [], "Q": [], "M": []}
        self.draw_register("A (Remainder)", 40, "#e74c3c")
        self.draw_register("Q (Quotient)", 100, "#3498db")
        self.draw_register("M (Divisor)", 160, "#f39c12")

        self.step_label = tk.Label(root, text="Click Start to begin", font=("Arial", 13, "italic"), bg="#e8f4fc", fg="darkblue")
        self.step_label.pack(pady=4)

        steps_frame = tk.Frame(root, bg="#ffffff", bd=2, relief="ridge")
        steps_frame.pack(padx=10, pady=6, fill="both", expand=True)

        tk.Label(steps_frame, text="📜 Algorithm Steps:", font=("Arial", 12, "bold"), bg="#ffffff").pack(anchor="w", padx=6, pady=4)

        self.steps_text = tk.Text(steps_frame, height=10, font=("Courier", 11), wrap="none", bg="#fdfdfd", fg="#333")
        self.steps_text.pack(side="left", fill="both", expand=True, padx=4, pady=4)

        vscrollbar = ttk.Scrollbar(steps_frame, command=self.steps_text.yview)
        vscrollbar.pack(side="right", fill="y")
        self.steps_text.config(yscrollcommand=vscrollbar.set)

        hscrollbar = ttk.Scrollbar(steps_frame, orient='horizontal', command=self.steps_text.xview)
        hscrollbar.pack(side='bottom', fill='x')
        self.steps_text.config(xscrollcommand=hscrollbar.set)

        self.result_label = tk.Label(root, text="", font=("Arial", 14, "bold"), fg="darkgreen", bg="#e8f4fc")
        self.result_label.pack(pady=5)

        controls = tk.Frame(root, bg="#e8f4fc")
        controls.pack(pady=6)

        self.btn_next = tk.Button(controls, text="➡ Next", command=self.next_step, state=tk.DISABLED,
                                  bg="#007bff", fg="white", font=("Arial", 11, "bold"), width=12)
        self.btn_next.grid(row=0, column=0, padx=6)

        self.btn_play = tk.Button(controls, text="⏩ Play All", command=self.play_all, state=tk.DISABLED,
                                  bg="#6f42c1", fg="white", font=("Arial", 11, "bold"), width=12)
        self.btn_play.grid(row=0, column=1, padx=6)

        self.btn_reset = tk.Button(controls, text="🔄 Reset", command=self.reset, state=tk.DISABLED,
                                   bg="#dc3545", fg="white", font=("Arial", 11, "bold"), width=12)
        self.btn_reset.grid(row=0, column=2, padx=6)

        self.steps_text.tag_config("current", background="yellow", foreground="black")

    def draw_register(self, label, y, color):
        self.canvas.create_text(60, y + self.bit_size // 2, text=label, font=("Arial", 12, "bold"), fill=color)
        for i in range(4):
            x = 180 + i * self.bit_size
            rect = self.canvas.create_rectangle(x, y, x + self.bit_size, y + self.bit_size,
                                                fill="black", outline=color, width=2)
            text = self.canvas.create_text(x + self.bit_size//2, y + self.bit_size//2,
                                           text="0", fill="lime", font=("Courier", 16, "bold"))
            key = label.split()[0]
            self.bit_labels[key].append((rect, text))

    def update_register(self, reg, value):
        bits = number_to_bits(value)
        for (_, text), bit in zip(self.bit_labels[reg], bits):
            self.canvas.itemconfig(text, text=str(bit))

    def create_steps(self):
        steps = []
        descs = []
        A = 0
        Q = self.dividend & 0b1111
        M = self.divisor & 0b1111

        for i in range(4):
            combined = ((A << 4) | Q) << 1
            A = (combined >> 4) & 0b1111
            Q = combined & 0b1111
            steps.append(('shift', number_to_bits(A), number_to_bits(Q)))
            descs.append(f"Step {i+1}a: Shift left → A={number_to_binary(A)} ({to_signed(A)}), Q={number_to_binary(Q)} ({Q})")

            if to_signed(A) >= 0:
                A_new = to_unsigned(to_signed(A) - to_signed(M))
                steps.append(('subtract', A_new))
                descs.append(f"Step {i+1}b: A ≥ 0 → A = A - M = {number_to_binary(A_new)} ({to_signed(A_new)})")
            else:
                A_new = to_unsigned(to_signed(A) + to_signed(M))
                steps.append(('add', A_new))
                descs.append(f"Step {i+1}b: A < 0 → A = A + M = {number_to_binary(A_new)} ({to_signed(A_new)})")

            A = A_new

            if to_signed(A) >= 0:
                Q = Q | 0b0001
                descs.append(f"Step {i+1}c: A ≥ 0 → set Q0 = 1 → Q = {number_to_binary(Q)} ({Q})")
            else:
                Q = Q & 0b1110
                descs.append(f"Step {i+1}c: A < 0 → set Q0 = 0 → Q = {number_to_binary(Q)} ({Q})")
            steps.append(('setQ', Q))

            steps.append(('snapshot', number_to_bits(A), number_to_bits(Q)))
            descs.append(f"Snapshot after Step {i+1}: A={number_to_binary(A)} ({to_signed(A)}), Q={number_to_binary(Q)} ({Q})")

        if to_signed(A) < 0:
            A_corr = to_unsigned(to_signed(A) + to_signed(M))
            steps.append(('final', A_corr))
            descs.append(f"Final correction: A < 0 → A = A + M = {number_to_binary(A_corr)} ({to_signed(A_corr)})")
            A = A_corr

        steps.append(('done', Q & 0b1111, A & 0b1111))
        descs.append(f"Result: Quotient = {number_to_binary(Q & 0b1111)} ({Q & 0b1111})   Remainder = {number_to_binary(A & 0b1111)} ({to_signed(A & 0b1111)})")

        return steps, descs

    def animate_shift(self, targetA_bits, targetQ_bits, step=0):
        if step == 0:
            self.step_label.config(text="Shifting A|Q left...")

        if step < self.bit_size:
            for reg in ("A", "Q"):
                for rect, text in self.bit_labels[reg]:
                    self.canvas.move(rect, -1, 0)
                    self.canvas.move(text, -1, 0)
            self.root.after(12, lambda: self.animate_shift(targetA_bits, targetQ_bits, step + 1))
        else:
            for idx, reg in enumerate(("A", "Q")):
                y = 40 if reg == "A" else 100
                for i, (rect, text) in enumerate(self.bit_labels[reg]):
                    x = 180 + i * self.bit_size
                    self.canvas.coords(rect, x, y, x + self.bit_size, y + self.bit_size)
                    self.canvas.coords(text, x + self.bit_size//2, y + self.bit_size//2)

            self.A = bits_to_int(targetA_bits)
            self.Q = bits_to_int(targetQ_bits)
            self.update_register("A", self.A)
            self.update_register("Q", self.Q)

            self.animating = False
            if self.auto_playing:
                self.root.after(500, self.next_step)

    def animate_flash(self, reg, color, final_val, count=0):
        if count < 6:
            fill = color if (count % 2 == 0) else "black"
            for rect, _ in self.bit_labels[reg]:
                self.canvas.itemconfig(rect, fill=fill)
            self.root.after(120, lambda: self.animate_flash(reg, color, final_val, count + 1))
        else:
            for rect, _ in self.bit_labels[reg]:
                self.canvas.itemconfig(rect, fill="black")
            if reg == "A":
                self.A = final_val
            elif reg == "Q":
                self.Q = final_val
            self.update_register(reg, final_val)
            self.animating = False
            if self.auto_playing:
                self.root.after(500, self.next_step)

    def highlight_step_line(self, idx):
        self.steps_text.tag_remove("current", "1.0", "end")
        line_no = idx + 1
        self.steps_text.tag_add("current", f"{line_no}.0", f"{line_no}.end")
        self.steps_text.see(f"{line_no}.0")

    def start_division(self):
        try:
            self.dividend = int(self.dividend_entry.get())
            self.divisor = int(self.divisor_entry.get())
            if not (0 <= self.dividend <= 15 and 1 <= self.divisor <= 15):
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Input", "Enter Dividend (0-15) and Divisor (1-15).")
            return

        self.A = 0
        self.Q = self.dividend & 0b1111
        self.M = self.divisor & 0b1111
        self.update_register("A", self.A)
        self.update_register("Q", self.Q)
        self.update_register("M", self.M)
        self.result_label.config(text="")

        self.steps, self.step_descriptions = self.create_steps()
        self.current_step = 0
        self.animating = False
        self.auto_playing = False

        self.steps_text.config(state="normal")
        self.steps_text.delete("1.0", "end")
        for line in self.step_descriptions:
            self.steps_text.insert("end", line + "\n")
        self.steps_text.config(state="disabled")

        self.step_label.config(text="Ready. Click Next or Play All.")
        self.btn_next.config(state=tk.NORMAL)
        self.btn_play.config(state=tk.NORMAL)
        self.btn_reset.config(state=tk.NORMAL)

    def next_step(self):
        if self.animating:
            return
        if self.current_step >= len(self.steps):
            return

        try:
            self.highlight_step_line(self.current_step)
        except Exception:
            pass

        action = self.steps[self.current_step]
        kind = action[0]

        if kind == 'shift':
            _, targetA_bits, targetQ_bits = action
            self.animating = True
            self.animate_shift(targetA_bits, targetQ_bits)
        elif kind == 'subtract':
            _, finalA = action
            self.animating = True
            self.step_label.config(text="Subtract M")
            self.animate_flash("A", "red", finalA)
        elif kind == 'add':
            _, finalA = action
            self.animating = True
            self.step_label.config(text="Add M")
            self.animate_flash("A", "blue", finalA)
        elif kind == 'setQ':
            _, newQ = action
            self.Q = newQ & 0b1111
            self.update_register("Q", self.Q)
            self.step_label.config(text=f"Set Q ← {number_to_binary(self.Q)}")
            if self.auto_playing:
                self.root.after(500, self.next_step)
        elif kind == 'snapshot':
            _, a_bits, q_bits = action
            self.A = bits_to_int(a_bits)
            self.Q = bits_to_int(q_bits)
            self.update_register("A", self.A)
            self.update_register("Q", self.Q)
            self.step_label.config(text=f"Snapshot: A={number_to_binary(self.A)}, Q={number_to_binary(self.Q)}")
            if self.auto_playing:
                self.root.after(400, self.next_step)
        elif kind == 'final':
            _, finalA = action
            self.animating = True
            self.step_label.config(text="Final Correction")
            self.animate_flash("A", "purple", finalA)
        elif kind == 'done':
            _, finalQ, finalA = action
            self.Q = finalQ & 0b1111
            self.A = finalA & 0b1111
            self.update_register("Q", self.Q)
            self.update_register("A", self.A)
            rem_signed = to_signed(self.A)
            self.step_label.config(text="✅ Division Complete!")
            self.result_label.config(
                text=(f"Quotient = {number_to_binary(self.Q)} ({self.Q})   "
                      f"Remainder = {number_to_binary(self.A)} ({rem_signed})")
            )
            self.auto_playing = False

        self.current_step += 1

    def play_all(self):
        if not self.auto_playing:
            self.auto_playing = True
            if self.current_step >= len(self.steps):
                self.current_step = 0
            self.next_step()

    def reset(self):
        self.A = self.Q = self.M = 0
        self.update_register("A", 0)
        self.update_register("Q", 0)
        self.update_register("M", 0)
        self.step_label.config(text="Click Start to begin")
        self.result_label.config(text="")
        self.steps = []
        self.step_descriptions = []
        self.current_step = 0
        self.animating = False
        self.auto_playing = False
        self.steps_text.config(state="normal")
        self.steps_text.delete("1.0", "end")
        self.steps_text.config(state="disabled")
        self.btn_next.config(state=tk.DISABLED)
        self.btn_play.config(state=tk.DISABLED)
        self.btn_reset.config(state=tk.DISABLED)

if __name__ == "__main__":
    root = tk.Tk()
    app = DivisionVisualizer(root)
    root.mainloop()
