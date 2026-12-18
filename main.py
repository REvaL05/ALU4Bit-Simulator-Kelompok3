"""Tkinter GUI for the 4-bit ALU simulator."""
import tkinter as tk
from tkinter import ttk, messagebox
from alu_core import simulate, OPERATIONS
from test_runner import run_all_tests


class ALUSimulator:
    def __init__(self, root):
        self.root = root
        self.root.title("ALU 4-bit Simulator | OARKOM Kelompok 3")
        self.root.geometry("940x720")
        self.root.minsize(820, 620)
        self.root.configure(bg="#f3f6fa")

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#f3f6fa")
        style.configure("TLabel", background="#f3f6fa", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground="#15324b")
        style.configure("Sub.TLabel", font=("Segoe UI", 9), foreground="#526579")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=8)
        style.configure("TLabelframe", background="#ffffff")
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"), foreground="#15324b")

        self.arch_var = tk.StringVar(value="proposed")
        self.op_var = tk.StringVar(value="ADD")
        self.a_var = tk.StringVar(value="10")
        self.b_var = tk.StringVar(value="3")

        outer = ttk.Frame(root, padding=18)
        outer.pack(fill="both", expand=True)

        ttk.Label(outer, text="ALU 4-BIT SIMULATOR", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            outer,
            text="Arithmetic Logic Unit | ADD • SUB • AND • OR | Baseline & Shared Adder-Subtractor",
            style="Sub.TLabel"
        ).pack(anchor="w", pady=(2, 14))

        controls = ttk.LabelFrame(outer, text="Input dan Pengaturan", padding=14)
        controls.pack(fill="x")

        row1 = ttk.Frame(controls)
        row1.pack(fill="x", pady=4)
        ttk.Label(row1, text="Operand A (0–15):").pack(side="left")
        self.a_spin = tk.Spinbox(row1, from_=0, to=15, width=8, textvariable=self.a_var, font=("Segoe UI", 11))
        self.a_spin.pack(side="left", padx=(8, 22))
        ttk.Label(row1, text="Operand B (0–15):").pack(side="left")
        self.b_spin = tk.Spinbox(row1, from_=0, to=15, width=8, textvariable=self.b_var, font=("Segoe UI", 11))
        self.b_spin.pack(side="left", padx=8)

        row2 = ttk.Frame(controls)
        row2.pack(fill="x", pady=8)
        ttk.Label(row2, text="Operasi:").pack(side="left")
        self.op_combo = ttk.Combobox(row2, textvariable=self.op_var, values=OPERATIONS, width=12, state="readonly")
        self.op_combo.pack(side="left", padx=(8, 22))
        ttk.Label(row2, text="Arsitektur:").pack(side="left")
        self.arch_combo = ttk.Combobox(
            row2, textvariable=self.arch_var,
            values=("proposed", "baseline"), width=18, state="readonly"
        )
        self.arch_combo.pack(side="left", padx=8)

        buttons = ttk.Frame(controls)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="HITUNG ALU", command=self.calculate).pack(side="left")
        ttk.Button(buttons, text="JALANKAN SELURUH UJI", command=self.run_tests).pack(side="left", padx=8)
        ttk.Button(buttons, text="BERSIHKAN", command=self.clear).pack(side="left")

        result_box = ttk.LabelFrame(outer, text="Hasil Simulasi", padding=14)
        result_box.pack(fill="x", pady=12)
        self.result_title = ttk.Label(result_box, text="Masukkan operand lalu tekan HITUNG ALU.", font=("Segoe UI", 12, "bold"))
        self.result_title.pack(anchor="w")
        self.result_detail = ttk.Label(result_box, text="", font=("Consolas", 11), justify="left")
        self.result_detail.pack(anchor="w", pady=(8, 0))
        self.compare_label = ttk.Label(result_box, text="", font=("Segoe UI", 9, "bold"))
        self.compare_label.pack(anchor="w", pady=(8, 0))

        trace_box = ttk.LabelFrame(outer, text="Jejak Proses / Integrasi Unit", padding=10)
        trace_box.pack(fill="both", expand=True)
        self.trace_text = tk.Text(trace_box, height=12, wrap="word", font=("Consolas", 9), bg="#ffffff", relief="flat")
        self.trace_text.pack(fill="both", expand=True)
        self.trace_text.insert("1.0", "Jejak proses akan ditampilkan di sini setelah simulasi dijalankan.")
        self.trace_text.configure(state="disabled")

        footer = ttk.Label(
            outer,
            text="Asumsi: operand unsigned 4-bit (0–15). SUB: C=1 berarti no-borrow; C=0 berarti borrow.",
            style="Sub.TLabel"
        )
        footer.pack(anchor="w", pady=(10, 0))

    def calculate(self):
        try:
            a = int(self.a_var.get())
            b = int(self.b_var.get())
            op = self.op_var.get()
            arch = self.arch_var.get()
            result = simulate(a, b, op, arch)
            other_arch = "baseline" if arch == "proposed" else "proposed"
            other = simulate(a, b, op, other_arch)

            self.result_title.configure(text=f"{op} | Arsitektur: {arch.upper()}")
            flag_text = ("Carry-out" if op == "ADD" else "No-borrow (C=1) / Borrow (C=0)" if op == "SUB" else "Tidak digunakan")
            self.result_detail.configure(
                text=f"A = {a:2d}  ({a:04b})\n"
                     f"B = {b:2d}  ({b:04b})\n"
                     f"Y = {result.y:2d}  ({result.y:04b})\n"
                     f"C = {result.c}  | {flag_text}\n"
                     f"Selector S1S0 = {result.operation_code}"
            )
            same = result.y == other.y and result.c == other.c
            self.compare_label.configure(
                text=f"Verifikasi silang dengan {other_arch.upper()}: "
                     f"{'SESUAI' if same else 'TIDAK SESUAI'} "
                     f"(Y={other.y:04b}, C={other.c})",
                foreground="#167245" if same else "#b42318"
            )
            self.trace_text.configure(state="normal")
            self.trace_text.delete("1.0", "end")
            self.trace_text.insert("1.0", "\n".join(result.trace))
            self.trace_text.configure(state="disabled")
        except Exception as exc:
            messagebox.showerror("Input / Simulasi tidak valid", str(exc))

    def run_tests(self):
        try:
            summary = run_all_tests()
            lines = [
                f"STATUS KESELURUHAN: {summary['overall_status']}",
                "",
                f"Skenario terarah per arsitektur: {summary['explicit_scenarios_per_architecture']}",
                f"Kombinasi exhaustive per arsitektur: {summary['exhaustive_combinations_per_architecture']}",
                ""
            ]
            for arch in ("baseline", "proposed"):
                e = summary["explicit_test_results"][arch]
                x = summary["exhaustive_test_results"][arch]
                lines.append(f"{arch.upper()}:")
                lines.append(f"  Skenario terarah: {e['passed']} PASS, {e['failed']} FAIL")
                lines.append(f"  Exhaustive: {x['passed']} PASS, {x['failed']} FAIL")
            lines += ["", "Hasil disimpan di folder outputs/."]
            self.trace_text.configure(state="normal")
            self.trace_text.delete("1.0", "end")
            self.trace_text.insert("1.0", "\n".join(lines))
            self.trace_text.configure(state="disabled")
            messagebox.showinfo("Pengujian selesai", f"Status: {summary['overall_status']}\nHasil CSV dan JSON tersimpan di folder outputs.")
        except Exception as exc:
            messagebox.showerror("Pengujian gagal", str(exc))

    def clear(self):
        self.a_var.set("0")
        self.b_var.set("0")
        self.op_var.set("ADD")
        self.result_title.configure(text="Masukkan operand lalu tekan HITUNG ALU.")
        self.result_detail.configure(text="")
        self.compare_label.configure(text="")
        self.trace_text.configure(state="normal")
        self.trace_text.delete("1.0", "end")
        self.trace_text.insert("1.0", "Jejak proses akan ditampilkan di sini setelah simulasi dijalankan.")
        self.trace_text.configure(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = ALUSimulator(root)
    root.mainloop()
