import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw
import datetime  # 新增：用于生成时间戳

class SignaturePad:
    def __init__(self, root):
        self.root = root
        self.root.title("签名板")

        # 画笔参数
        self.pen_color = "black"
        self.pen_width = 3
        self.bg_display = "white"
        self.width = 600
        self.height = 300

        # 创建画布
        self.canvas = tk.Canvas(
            root, width=self.width, height=self.height,
            bg=self.bg_display, cursor="cross"
        )
        self.canvas.pack(pady=10)

        # 按钮框架
        btn_frame = tk.Frame(root)
        btn_frame.pack(pady=5)

        # 新增：文件名输入框（核心修改）
        tk.Label(btn_frame, text="文件名:").pack(side=tk.LEFT, padx=5)
        self.filename_entry = tk.Entry(btn_frame, width=15)
        self.filename_entry.pack(side=tk.LEFT, padx=5)

        # 功能按钮
        tk.Button(btn_frame, text="清除", command=self.clear_canvas).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="保存", command=self.save_signature).pack(side=tk.LEFT, padx=5)

        # 画笔粗细调节
        tk.Label(btn_frame, text="粗细:").pack(side=tk.LEFT, padx=(20, 5))
        self.scale = tk.Scale(btn_frame, from_=1, to=10, orient=tk.HORIZONTAL,
                              length=100, command=self.change_width)
        self.scale.set(self.pen_width)
        self.scale.pack(side=tk.LEFT)

        # 鼠标事件绑定
        self.canvas.bind("<Button-1>", self.start_draw)
        self.canvas.bind("<B1-Motion>", self.draw)
        self.canvas.bind("<ButtonRelease-1>", self.stop_draw)

        # 初始化PIL透明图像
        self.image = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        self.draw_obj = ImageDraw.Draw(self.image)

        # 绘图参数
        self.last_x = None
        self.last_y = None
        self.is_drawing = False

    def change_width(self, val):
        self.pen_width = int(val)

    def start_draw(self, event):
        self.is_drawing = True
        self.last_x = event.x
        self.last_y = event.y

    def draw(self, event):
        if not self.is_drawing:
            return
        x, y = event.x, event.y
        # 画布预览线条
        self.canvas.create_line(
            self.last_x, self.last_y, x, y,
            fill=self.pen_color, width=self.pen_width, capstyle=tk.ROUND, smooth=True
        )
        # PIL图像绘制（透明背景）
        self.draw_obj.line(
            [self.last_x, self.last_y, x, y],
            fill=(0, 0, 0, 255),
            width=self.pen_width
        )
        self.last_x = x
        self.last_y = y

    def stop_draw(self, event):
        self.is_drawing = False
        self.last_x = None
        self.last_y = None

    def clear_canvas(self):
        """清空画布和图像"""
        self.canvas.delete("all")
        self.image = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
        self.draw_obj = ImageDraw.Draw(self.image)

    def save_signature(self):
        """核心修改：用户输入文件名+时间戳 保存PNG"""
        # 1. 获取用户输入的文件名
        user_input = self.filename_entry.get().strip()
        if not user_input:
            messagebox.showwarning("提示", "请先输入文件名！")
            return

        # 2. 生成精确到秒的时间戳（格式：年月日_时分秒）
        time_str = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # 3. 拼接最终文件名：用户名_时间戳.png
        save_name = f"{user_input}_{time_str}.png"

        try:
            # 4. 直接保存PNG透明图片
            self.image.save(save_name)
            # 保存成功后清空输入框
            self.filename_entry.delete(0, tk.END)
            messagebox.showinfo("保存成功", f"文件已保存：\n{save_name}")
        except Exception as e:
            messagebox.showerror("保存失败", f"错误信息：{str(e)}")

def start_pad():
    root = tk.Tk()
    app = SignaturePad(root)
    root.mainloop()

if __name__ == "__main__":
    start_pad()