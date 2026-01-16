import tkinter as tk
from tkinter import ttk
import json
import os
from datetime import datetime

class TextLogApp:
    def __init__(self, root):
        self.root = root
        self.root.title("텍스트 로거")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        
        self.data_file = "data.json"
        self.load_data()
        
        # UI 구성
        self.setup_ui()
    
    def setup_ui(self):
        # 입력 레이블, 입력칸, 저장 버튼을 한 줄로
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=10, padx=10, fill="x")
        
        input_label = tk.Label(input_frame, text="입력할 문자열:", font=("Arial", 10), width=12)
        input_label.pack(side="left", padx=(0, 5))
        
        # 입력칸
        self.input_entry = tk.Entry(input_frame, font=("Arial", 12))
        self.input_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.input_entry.bind("<Return>", lambda e: self.save_data())
        self.input_entry.bind("<Button-1>", self.on_entry_click)
        
        # 저장 버튼
        save_button = tk.Button(
            input_frame, 
            text="저장", 
            font=("Arial", 11, "bold"),
            bg="#4CAF50",
            fg="white",
            command=self.save_data,
            width=10
        )
        save_button.pack(side="left", padx=(5, 0))
        
        # 콤보박스 레이블
        combo_label = tk.Label(self.root, text="날짜 선택:", font=("Arial", 10))
        combo_label.pack(pady=(15, 0), padx=10, anchor="w")
        
        # 콤보박스
        self.date_combo = ttk.Combobox(
            self.root,
            font=("Arial", 11),
            state="readonly",
            width=48
        )
        self.date_combo.pack(pady=10, padx=10, fill="x")
        self.date_combo.bind("<<ComboboxSelected>>", self.on_date_selected)
        
        # 결과 표시 레이블
        result_label = tk.Label(self.root, text="선택한 날짜의 데이터:", font=("Arial", 10))
        result_label.pack(pady=(15, 0), padx=10, anchor="w")
        
        # 결과 표시 프레임
        result_frame = tk.Frame(self.root)
        result_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        # 스크롤바 추가
        scrollbar = tk.Scrollbar(result_frame)
        scrollbar.pack(side="right", fill="y")
        
        self.result_text = tk.Text(
            result_frame,
            font=("Arial", 10),
            height=12,
            width=70,
            yscrollcommand=scrollbar.set
        )
        self.result_text.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.result_text.yview)
        self.result_text.config(state="disabled")
        
        # 줄 번호 선택 및 삭제 프레임
        delete_frame = tk.Frame(self.root)
        delete_frame.pack(pady=10, padx=10, fill="x")
        
        delete_label = tk.Label(delete_frame, text="삭제할 줄:", font=("Arial", 10), width=10)
        delete_label.pack(side="left", padx=(0, 5))
        
        self.line_combo = ttk.Combobox(
            delete_frame,
            font=("Arial", 10),
            state="readonly",
            width=10
        )
        self.line_combo.pack(side="left", padx=5)
        
        delete_button = tk.Button(
            delete_frame,
            text="삭제",
            font=("Arial", 10, "bold"),
            bg="#f44336",
            fg="white",
            command=self.delete_selected_line,
            width=10
        )
        delete_button.pack(side="left", padx=5)
        
        # 초기 콤보박스 업데이트
        self.update_combo_box()
    
    def load_data(self):
        """JSON 파일에서 데이터 로드"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.data = json.load(f)
            except:
                self.data = {}
        else:
            self.data = {}
    
    def save_data_to_file(self):
        """데이터를 JSON 파일에 저장"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    def save_data(self):
        """입력한 데이터 저장"""
        text = self.input_entry.get().strip()
        
        if not text:
            return
        
        # 현재 날짜와 시간 획득
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H:%M:%S")
        
        # 데이터 구조: {날짜: [{time: ..., text: ...}, ...]}
        if date_str not in self.data:
            self.data[date_str] = []
        
        self.data[date_str].append({
            "time": time_str,
            "text": text
        })
        
        # 파일에 저장
        self.save_data_to_file()
        
        # 입력칸 초기화
        self.input_entry.delete(0, tk.END)
        
        # 콤보박스 업데이트
        self.update_combo_box()
    
    def update_combo_box(self):
        """콤보박스에 날짜 목록 업데이트"""
        dates = sorted(self.data.keys(), reverse=True)
        self.date_combo['values'] = dates
        
        # 마지막에 추가된 날짜 자동 선택
        if dates:
            self.date_combo.current(0)
            self.on_date_selected(None)
        else:
            self.line_combo['values'] = []
    
    def on_date_selected(self, event):
        """콤보박스에서 날짜 선택 시"""
        selected_date = self.date_combo.get()
        
        if not selected_date or selected_date not in self.data:
            self.result_text.config(state="normal")
            self.result_text.delete(1.0, tk.END)
            self.result_text.config(state="disabled")
            self.line_combo['values'] = []
            return
        
        # 선택한 날짜의 데이터 표시
        entries = self.data[selected_date]
        
        self.result_text.config(state="normal")
        self.result_text.delete(1.0, tk.END)
        
        line_numbers = []
        for idx, entry in enumerate(entries, 1):
            time = entry.get("time", "")
            text = entry.get("text", "")
            self.result_text.insert(tk.END, f"{idx}. {time}  |  {text}\n")
            line_numbers.append(str(idx))
        
        self.result_text.config(state="disabled")
        
        # 줄 번호 콤보박스 업데이트
        self.line_combo['values'] = line_numbers
    
    def on_entry_click(self, event):
        """입력칸 클릭 시 클립보드 내용 자동 붙여넣기"""
        try:
            clipboard_content = self.root.clipboard_get()
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, clipboard_content)
        except:
            pass
    
    def delete_selected_line(self):
        """선택한 줄 번호의 데이터만 삭제"""
        selected_date = self.date_combo.get()
        selected_line = self.line_combo.get()
        
        if not selected_date or not selected_line:
            return
        
        try:
            line_num = int(selected_line) - 1
            
            if selected_date in self.data and 0 <= line_num < len(self.data[selected_date]):
                del self.data[selected_date][line_num]
                self.save_data_to_file()
                self.on_date_selected(None)
        except ValueError:
            pass
    
    def delete_selected_date(self):
        """선택한 날짜의 모든 데이터 삭제"""
        selected_date = self.date_combo.get()
        
        if not selected_date:
            return
        
        if selected_date in self.data:
            del self.data[selected_date]
            self.save_data_to_file()
            self.update_combo_box()
            
            # 결과 표시 초기화
            self.result_text.config(state="normal")
            self.result_text.delete(1.0, tk.END)
            self.result_text.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = TextLogApp(root)
    root.mainloop()
