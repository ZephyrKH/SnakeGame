import tkinter as tk
from tkinter import ttk, messagebox
import random
import sqlite3

# ==================== 数据库模块 ====================
class DataBase:
    def __init__(self):
        self.conn = sqlite3.connect("snake_game_data.db")
        self.cur = self.conn.cursor()
        self.create_table()

    def create_table(self):
        # 用户表
        self.cur.execute('''
        CREATE TABLE IF NOT EXISTS user_info (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )''')
        # 游戏记录表
        self.cur.execute('''
        CREATE TABLE IF NOT EXISTS game_score (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            uid INTEGER,
            score INTEGER,
            play_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(uid) REFERENCES user_info(user_id)
        )''')
        self.conn.commit()

    # 注册
    def user_register(self, name, pwd):
        try:
            self.cur.execute("INSERT INTO user_info(username,password) VALUES(?,?)",(name,pwd))
            self.conn.commit()
            return True
        except:
            return False

    # 登录
    def user_login(self, name, pwd):
        self.cur.execute("SELECT user_id FROM user_info WHERE username=? AND password=?",(name,pwd))
        res = self.cur.fetchone()
        return res[0] if res else None

    # 保存分数
    def save_game_score(self, uid, scr):
        self.cur.execute("INSERT INTO game_score(uid,score) VALUES(?,?)",(uid,scr))
        self.conn.commit()

    # 获取排行榜 最高分降序
    def get_ranking_list(self):
        sql = '''
        SELECT u.username,MAX(g.score) max_scr
        FROM game_score g
        LEFT JOIN user_info u ON g.uid=u.user_id
        GROUP BY u.username
        ORDER BY max_scr DESC
        '''
        self.cur.execute(sql)
        return self.cur.fetchall()

    # 个人游玩记录
    def get_my_record(self, uid):
        self.cur.execute("SELECT score,play_time FROM game_score WHERE uid=? ORDER BY play_time DESC",(uid,))
        return self.cur.fetchall()

# ==================== 贪吃蛇游戏窗口（美化版） ====================
class BeautifulSnakeGame:
    def __init__(self, root_win, user_id, username, back_func):
        self.root = root_win
        self.uid = user_id
        self.uname = username
        self.back_home = back_func

        # 游戏子窗口
        self.game_win = tk.Toplevel(root_win)
        self.game_win.title("炫酷贪吃蛇游戏")
        self.game_win.geometry("650x480")
        self.game_win.resizable(False, False)
        self.game_win.configure(bg="#1E293B")

        # 顶部信息栏
        top_frame = tk.Frame(self.game_win, bg="#334155", height=50)
        top_frame.pack(fill=tk.X)
        top_frame.pack_propagate(False)

        tk.Label(top_frame, text=f"玩家：{self.uname}", font=("微软雅黑",12),
                 bg="#334155", fg="#38BDF8").place(x=20,y=12)
        self.score_text = tk.Label(top_frame, text="当前分数：0", font=("微软雅黑",12),
                                    bg="#334155", fg="#FBBF24")
        self.score_text.place(x=280,y=12)
        tk.Label(top_frame, text="方向键操控 | 撞墙/撞身结束", font=("微软雅黑",10),
                 bg="#334155", fg="#94A3B8").place(x=450,y=12)

        # 游戏画布
        self.game_canvas = tk.Canvas(self.game_win, bg="#0F172A", width=620, height=400,
                                     highlightthickness=2, highlightbackground="#475569")
        self.game_canvas.pack(pady=15)

        # 游戏参数
        self.grid_size = 20
        self.snake_body = [[300,200],[280,200],[260,200]]
        self.move_x = self.grid_size
        self.move_y = 0
        self.food_pos = None
        self.now_score = 0
        self.game_running = True

        self.create_food()
        self.game_win.bind("<Key>", self.control_key)
        self.game_canvas.focus_set()
        self.game_loop()

    # 随机生成食物
    def create_food(self):
        max_x = (620 - self.grid_size) // self.grid_size
        max_y = (400 - self.grid_size) // self.grid_size
        food_x = random.randint(0, max_x) * self.grid_size
        food_y = random.randint(0, max_y) * self.grid_size
        self.food_pos = [food_x, food_y]

    # 键盘控制
    def control_key(self, event):
        key = event.keysym
        if key == "Up" and self.move_y == 0:
            self.move_x = 0
            self.move_y = -self.grid_size
        elif key == "Down" and self.move_y == 0:
            self.move_x = 0
            self.move_y = self.grid_size
        elif key == "Left" and self.move_x == 0:
            self.move_x = -self.grid_size
            self.move_y = 0
        elif key == "Right" and self.move_x == 0:
            self.move_x = self.grid_size
            self.move_y = 0

    # 绘制游戏元素
    def draw_game(self):
        self.game_canvas.delete("all")
        # 绘制蛇身 渐变绿色
        for idx, (x,y) in enumerate(self.snake_body):
            color = "#22C55E" if idx==0 else "#4ADE80"
            self.game_canvas.create_oval(x+2, y+2, x+self.grid_size-2, y+self.grid_size-2, fill=color, outline="#16A34A")
        # 绘制食物 橙红色圆形
        fx, fy = self.food_pos
        self.game_canvas.create_oval(fx+3, fy+3, fx+self.grid_size-3, fy+self.grid_size-3, fill="#F97316", outline="#EA580C")
        # 更新分数显示
        self.score_text.config(text=f"当前分数：{self.now_score}")

    # 游戏主循环
    def game_loop(self):
        if not self.game_running:
            return
        head_x, head_y = self.snake_body[0]
        new_head = [head_x+self.move_x, head_y+self.move_y]
        # 边界判定
        if new_head[0]<0 or new_head[0]>=620 or new_head[1]<0 or new_head[1]>=400 or new_head in self.snake_body:
            self.game_running = False
            db.save_game_score(self.uid, self.now_score)
            messagebox.showinfo("游戏结束", f"本局最终得分：{self.now_score}\n分数已自动保存！")
            self.game_win.destroy()
            self.back_home()
            return
        # 移动逻辑
        self.snake_body.insert(0, new_head)
        if new_head == self.food_pos:
            self.now_score += 1
            self.create_food()
        else:
            self.snake_body.pop()
        self.draw_game()
        self.game_win.after(110, self.game_loop)

# ==================== 美化主界面系统 ====================
class MainHomeUI:
    def __init__(self, root):
        self.root = root
        self.root.title("贪吃蛇游戏中心")
        self.root.geometry("700x520")
        self.root.resizable(False, False)
        # 主界面渐变底色
        self.root.configure(bg="#0F172A")
        self.db = DataBase()
        self.login_uid = None
        self.login_name = None
        self.init_home_page()

    # 清空页面组件
    def clear_all_widget(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # 首页主界面
    def init_home_page(self):
        self.clear_all_widget()
        # 大标题
        title_label = tk.Label(self.root, text="🐍 趣味贪吃蛇游戏平台", font=("微软雅黑",30,"bold"),
                                bg="#0F172A", fg="#38BDF8")
        title_label.pack(pady=30)

        # 登录状态提示
        if self.login_name:
            state_text = f"✅ 已登录用户：{self.login_name}"
            state_color = "#4ADE80"
        else:
            state_text = "❌ 暂未登录，请先登录账号"
            state_color = "#F87171"
        tk.Label(self.root, text=state_text, font=("微软雅黑",14), bg="#0F172A", fg=state_color).pack()

        # 按钮容器
        btn_frame = tk.Frame(self.root, bg="#0F172A")
        btn_frame.pack(pady=40)

        # 自定义美化按钮样式
        style = ttk.Style()
        style.configure("BigBtn.TButton", font=("微软雅黑",13), width=18)

        ttk.Button(btn_frame, text="用户登录", style="BigBtn.TButton", command=self.go_login).grid(row=0,column=0,padx=15,pady=12)
        ttk.Button(btn_frame, text="账号注册", style="BigBtn.TButton", command=self.go_register).grid(row=0,column=1,padx=15,pady=12)
        ttk.Button(btn_frame, text="开始游戏", style="BigBtn.TButton", command=self.open_game).grid(row=1,column=0,padx=15,pady=12)
        ttk.Button(btn_frame, text="分数排行榜", style="BigBtn.TButton", command=self.open_rank).grid(row=1,column=1,padx=15,pady=12)
        ttk.Button(btn_frame, text="个人游玩记录", style="BigBtn.TButton", command=self.open_record).grid(row=2,column=0,columnspan=2,pady=12)


    # 登录页面
    def go_login(self):
        self.clear_all_widget()
        tk.Label(self.root, text="用户登录", font=("微软雅黑",26,"bold"), bg="#0F172A", fg="#38BDF8").pack(pady=35)
        login_box = tk.Frame(self.root, bg="#1E293B", bd=3, relief=tk.RIDGE)
        login_box.pack(pady=10,padx=80,fill=tk.X)

        tk.Label(login_box, text="用户名：", font=("微软雅黑",13), bg="#1E293B", fg="white").grid(row=0,column=0,padx=25,pady=20)
        user_entry = ttk.Entry(login_box, font=("微软雅黑",12), width=25)
        user_entry.grid(row=0,column=1)

        tk.Label(login_box, text="密    码：", font=("微软雅黑",13), bg="#1E293B", fg="white").grid(row=1,column=0,padx=25,pady=20)
        pwd_entry = ttk.Entry(login_box, font=("微软雅黑",12), width=25, show="●")
        pwd_entry.grid(row=1,column=1)

        def confirm_login():
            un = user_entry.get().strip()
            pw = pwd_entry.get().strip()
            if not un or not pw:
                messagebox.showwarning("提示","用户名和密码不能为空！")
                return
            res_id = self.db.user_login(un,pw)
            if res_id:
                self.login_uid = res_id
                self.login_name = un
                messagebox.showinfo("登录成功","欢迎进入游戏平台！")
                self.init_home_page()
            else:
                messagebox.showerror("登录失败","用户名或密码错误！")

        btn_frame = tk.Frame(self.root, bg="#0F172A")
        btn_frame.pack(pady=25)
        ttk.Button(btn_frame, text="确认登录", command=confirm_login, width=15).grid(row=0,column=0,padx=20)
        ttk.Button(btn_frame, text="返回首页", command=self.init_home_page, width=15).grid(row=0,column=1,padx=20)

    # 注册页面
    def go_register(self):
        self.clear_all_widget()
        tk.Label(self.root, text="新用户注册", font=("微软雅黑",26,"bold"), bg="#0F172A", fg="#FBBF24").pack(pady=35)
        reg_box = tk.Frame(self.root, bg="#1E293B", bd=3, relief=tk.RIDGE)
        reg_box.pack(pady=10,padx=80,fill=tk.X)

        tk.Label(reg_box, text="设置账号：", font=("微软雅黑",13), bg="#1E293B", fg="white").grid(row=0,column=0,padx=25,pady=20)
        reg_user = ttk.Entry(reg_box, font=("微软雅黑",12), width=25)
        reg_user.grid(row=0,column=1)

        tk.Label(reg_box, text="设置密码：", font=("微软雅黑",13), bg="#1E293B", fg="white").grid(row=1,column=0,padx=25,pady=20)
        reg_pwd = ttk.Entry(reg_box, font=("微软雅黑",12), width=25, show="●")
        reg_pwd.grid(row=1,column=1)

        def confirm_reg():
            n = reg_user.get().strip()
            p = reg_pwd.get().strip()
            if len(n)<2 or len(p)<2:
                messagebox.showwarning("输入错误","账号密码长度不能太短！")
                return
            if self.db.user_register(n,p):
                messagebox.showinfo("注册成功","账号创建成功，快去登录吧！")
                self.init_home_page()
            else:
                messagebox.showerror("注册失败","该账号已被占用！")

        btn_frame = tk.Frame(self.root, bg="#0F172A")
        btn_frame.pack(pady=25)
        ttk.Button(btn_frame, text="提交注册", command=confirm_reg, width=15).grid(row=0,column=0,padx=20)
        ttk.Button(btn_frame, text="返回首页", command=self.init_home_page, width=15).grid(row=0,column=1,padx=20)

    # 开启游戏
    def open_game(self):
        if not self.login_uid:
            messagebox.showwarning("权限不足","请先登录个人账号再开始游戏！")
            return
        BeautifulSnakeGame(self.root, self.login_uid, self.login_name, self.init_home_page)

    # 排行榜页面
    def open_rank(self):
        self.clear_all_widget()
        tk.Label(self.root, text="🏆 全局分数排行榜", font=("微软雅黑",25,"bold"), bg="#0F172A", fg="#FBBF24").pack(pady=30)
        rank_list = self.db.get_ranking_list()
        show_frame = tk.Frame(self.root, bg="#1E293B", bd=2)
        show_frame.pack(fill=tk.X,padx=60)

        tk.Label(show_frame,text="排名",font=("微软雅黑",14,"bold"),bg="#334155",fg="white",width=10).grid(row=0,column=0,pady=12)
        tk.Label(show_frame,text="玩家昵称",font=("微软雅黑",14,"bold"),bg="#334155",fg="white",width=20).grid(row=0,column=1)
        tk.Label(show_frame,text="最高分数",font=("微软雅黑",14,"bold"),bg="#334155",fg="white",width=15).grid(row=0,column=2)

        for idx, (name,scr) in enumerate(rank_list[:12],1):
            c = "#E2E8F0" if idx%2==0 else "#94A3B8"
            tk.Label(show_frame,text=f"{idx}",font=("微软雅黑",12),bg="#1E293B",fg=c,width=10).grid(row=idx,column=0,pady=6)
            tk.Label(show_frame,text=name,font=("微软雅黑",12),bg="#1E293B",fg=c,width=20).grid(row=idx,column=1)
            tk.Label(show_frame,text=str(scr),font=("微软雅黑",12),bg="#1E293B",fg=c,width=15).grid(row=idx,column=2)

        ttk.Button(self.root,text="返回首页",command=self.init_home_page,width=20).pack(pady=30)

    # 个人记录页面
    def open_record(self):
        self.clear_all_widget()
        tk.Label(self.root, text="📜 我的全部游玩记录", font=("微软雅黑",25,"bold"), bg="#0F172A", fg="#4ADE80").pack(pady=30)
        if not self.login_uid:
            tk.Label(self.root,text="请先登录账号查看个人记录",font=("微软雅黑",16),bg="#0F172A",fg="#F87171").pack()
        else:
            record_data = self.db.get_my_record(self.login_uid)
            rec_frame = tk.Frame(self.root, bg="#1E293B", bd=2)
            rec_frame.pack(fill=tk.X,padx=60)
            tk.Label(rec_frame,text="游玩分数",font=("微软雅黑",13,"bold"),bg="#334155",fg="white",width=15).grid(row=0,column=0,pady=12)
            tk.Label(rec_frame,text="游玩时间",font=("微软雅黑",13,"bold"),bg="#334155",fg="white",width=35).grid(row=0,column=1)
            for i,(s,t) in enumerate(record_data[:15],1):
                tk.Label(rec_frame,text=str(s),font=("微软雅黑",11),bg="#1E293B",fg="#E2E8F0",width=15).grid(row=i,column=0,pady=5)
                tk.Label(rec_frame,text=str(t)[:18],font=("微软雅黑",11),bg="#1E293B",fg="#E2E8F0",width=35).grid(row=i,column=1)
        ttk.Button(self.root,text="返回首页",command=self.init_home_page,width=20).pack(pady=30)

# ==================== 程序入口 ====================
if __name__ == "__main__":
    db = DataBase()
    main_root = tk.Tk()
    app = MainHomeUI(main_root)
    main_root.mainloop()