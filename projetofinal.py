import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector

# ============================
# BANCO DE DADOS (MySQL)
# ============================
def conectar():
    conn = mysql.connector.connect(
        host="localhost",       # servidor MySQL
        user="root",            # usuário do MySQL (padrão XAMPP é root)
        password="",            # senha do MySQL (normalmente vazia no XAMPP)
        database="lanchonete"   # nome do banco que você criou no phpMyAdmin
    )
    return conn

# ============================
# INSERIR PRODUTOS INICIAIS
# ============================
def inserir_produtos_iniciais():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM produtos")
    qtd = c.fetchone()[0]
    if qtd == 0:  # só insere se não tiver nada
        produtos = [
            ("X-Burger", 12.50),
            ("X-Salada", 14.00),
            ("X-Bacon", 16.00),
            ("X-Tudo", 20.00),
            ("Hot Dog", 10.00),
            ("Batata Frita", 8.00),
            ("Coca-Cola Lata", 6.00),
            ("Guaraná Lata", 6.00),
            ("Suco Natural", 7.50),
            ("Milkshake", 12.00)
        ]
        c.executemany("INSERT INTO produtos (nome, preco) VALUES (%s,%s)", produtos)
        conn.commit()
    conn.close()

# ============================
# CLASSE PRINCIPAL
# ============================
class LanchoneteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Controle de Lanchonete")
        self.root.geometry("700x500")
        self.usuario_logado = None
        self.carrinho = []  # lista de tuplas (produto_id, nome, preco, qtd)
        self.tela_boas_vindas()

    # ----------------------------
    # Tela 1 - Boas-vindas
    # ----------------------------
    def tela_boas_vindas(self):
        self.limpar_tela()
        tk.Label(self.root, text="🍔 Bem-vindo à Lanchonete", font=("Arial", 18)).pack(pady=50)
        tk.Button(self.root, text="Login", command=self.tela_login, width=20).pack(pady=10)
        tk.Button(self.root, text="Cadastrar Cliente", command=self.tela_cadastro_cliente, width=20).pack(pady=10)

    # ----------------------------
    # Tela 2 - Login
    # ----------------------------
    def tela_login(self):
        self.limpar_tela()
        tk.Label(self.root, text="Login", font=("Arial", 16)).pack(pady=20)

        tk.Label(self.root, text="Usuário:").pack()
        usuario_entry = tk.Entry(self.root)
        usuario_entry.pack()

        tk.Label(self.root, text="Senha:").pack()
        senha_entry = tk.Entry(self.root, show="*")
        senha_entry.pack()

        def autenticar():
            conn = conectar()
            c = conn.cursor()
            c.execute("SELECT * FROM usuarios WHERE nome=%s AND senha=%s", 
                      (usuario_entry.get(), senha_entry.get()))
            user = c.fetchone()
            conn.close()

            if user:
                self.usuario_logado = {"id": user[0], "nome": user[1], "tipo": user[3]}
                if user[3] == "admin":
                    self.tela_dashboard_admin()
                else:
                    self.tela_dashboard_cliente()
            else:
                messagebox.showerror("Erro", "Usuário ou senha inválidos.")

        tk.Button(self.root, text="Entrar", command=autenticar).pack(pady=10)
        tk.Button(self.root, text="Voltar", command=self.tela_boas_vindas).pack()

    # ----------------------------
    # Tela 3 - Cadastro Cliente
    # ----------------------------
    def tela_cadastro_cliente(self):
        self.limpar_tela()
        tk.Label(self.root, text="Cadastro de Cliente", font=("Arial", 16)).pack(pady=20)

        tk.Label(self.root, text="Nome:").pack()
        nome_entry = tk.Entry(self.root)
        nome_entry.pack()

        tk.Label(self.root, text="Senha:").pack()
        senha_entry = tk.Entry(self.root, show="*")
        senha_entry.pack()

        def cadastrar():
            conn = conectar()
            c = conn.cursor()
            c.execute("INSERT INTO usuarios (nome, senha, tipo) VALUES (%s, %s, %s)", 
                      (nome_entry.get(), senha_entry.get(), "cliente"))
            conn.commit()
            conn.close()
            messagebox.showinfo("Sucesso", "Cadastro realizado com sucesso!")
            self.tela_login()

        tk.Button(self.root, text="Cadastrar", command=cadastrar).pack(pady=10)
        tk.Button(self.root, text="Voltar", command=self.tela_boas_vindas).pack()

    # ----------------------------
    # Tela 4 - Dashboard Cliente
    # ----------------------------
    def tela_dashboard_cliente(self):
        self.limpar_tela()
        tk.Label(self.root, text=f"Olá, {self.usuario_logado['nome']} (Cliente)", font=("Arial", 16)).pack(pady=20)
        tk.Button(self.root, text="Ver Cardápio", command=self.tela_cardapio).pack(pady=5)
        tk.Button(self.root, text="Meu Carrinho", command=self.tela_carrinho).pack(pady=5)
        tk.Button(self.root, text="Histórico de Pedidos", command=self.tela_historico).pack(pady=5)
        tk.Button(self.root, text="Sair", command=self.tela_boas_vindas).pack(pady=20)

    # ----------------------------
    # Tela 5 - Cardápio
    # ----------------------------
    def tela_cardapio(self):
        self.limpar_tela()
        tk.Label(self.root, text="Cardápio", font=("Arial", 16)).pack(pady=20)

        tree = ttk.Treeview(self.root, columns=("ID","Nome","Preço"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Nome", text="Nome")
        tree.heading("Preço", text="Preço (R$)")
        tree.pack(fill="both", expand=True)

        conn = conectar()
        c = conn.cursor()
        c.execute("SELECT * FROM produtos")
        for row in c.fetchall():
            tree.insert("", "end", values=row)
        conn.close()

        tk.Label(self.root, text="Digite o ID do produto:").pack()
        id_entry = tk.Entry(self.root)
        id_entry.pack()

        tk.Label(self.root, text="Quantidade:").pack()
        qtd_entry = tk.Entry(self.root)
        qtd_entry.pack()

        def adicionar():
            conn = conectar()
            c = conn.cursor()
            c.execute("SELECT * FROM produtos WHERE id=%s", (id_entry.get(),))
            prod = c.fetchone()
            conn.close()
            if prod:
                self.carrinho.append((prod[0], prod[1], prod[2], int(qtd_entry.get())))
                messagebox.showinfo("Sucesso", f"{prod[1]} adicionado ao carrinho!")
            else:
                messagebox.showerror("Erro", "Produto não encontrado!")

        tk.Button(self.root, text="Adicionar ao Carrinho", command=adicionar).pack(pady=5)
        tk.Button(self.root, text="Voltar", command=self.tela_dashboard_cliente).pack(pady=10)

    # ----------------------------
    # Tela 6 - Carrinho
    # ----------------------------
    def tela_carrinho(self):
        self.limpar_tela()
        tk.Label(self.root, text="Meu Carrinho", font=("Arial", 16)).pack(pady=20)

        tree = ttk.Treeview(self.root, columns=("Nome","Preço","Qtd","Subtotal"), show="headings")
        tree.heading("Nome", text="Produto")
        tree.heading("Preço", text="Preço")
        tree.heading("Qtd", text="Qtd")
        tree.heading("Subtotal", text="Subtotal")
        tree.pack(fill="both", expand=True)

        total = 0
        for prod in self.carrinho:
            subtotal = prod[2] * prod[3]
            total += subtotal
            tree.insert("", "end", values=(prod[1], prod[2], prod[3], subtotal))

        tk.Label(self.root, text=f"Total: R$ {total:.2f}", font=("Arial",14)).pack(pady=10)

        def finalizar():
            conn = conectar()
            c = conn.cursor()
            c.execute("INSERT INTO pedidos (usuario_id, total, status) VALUES (%s,%s,%s)", 
                      (self.usuario_logado['id'], total, "Em preparo"))
            pedido_id = c.lastrowid

            for prod in self.carrinho:
                c.execute("INSERT INTO itens_pedido (pedido_id, produto_id, quantidade) VALUES (%s,%s,%s)", 
                          (pedido_id, prod[0], prod[3]))
            conn.commit()
            conn.close()
            self.carrinho = []
            messagebox.showinfo("Sucesso", "Pedido realizado com sucesso!")
            self.tela_dashboard_cliente()

        tk.Button(self.root, text="Finalizar Pedido", command=finalizar).pack(pady=5)
        tk.Button(self.root, text="Voltar", command=self.tela_dashboard_cliente).pack(pady=10)

    # ----------------------------
    # Tela 7 - Histórico
    # ----------------------------
    def tela_historico(self):
        self.limpar_tela()
        tk.Label(self.root, text="Histórico de Pedidos", font=("Arial", 16)).pack(pady=20)

        tree = ttk.Treeview(self.root, columns=("ID","Total","Status"), show="headings")
        tree.heading("ID", text="Pedido")
        tree.heading("Total", text="Total")
        tree.heading("Status", text="Status")
        tree.pack(fill="both", expand=True)

        conn = conectar()
        c = conn.cursor()
        c.execute("SELECT id, total, status FROM pedidos WHERE usuario_id=%s", 
                  (self.usuario_logado['id'],))
        for row in c.fetchall():
            tree.insert("", "end", values=row)
        conn.close()

        tk.Button(self.root, text="Voltar", command=self.tela_dashboard_cliente).pack(pady=10)

    # ----------------------------
    # Tela 9 - Dashboard Admin
    # ----------------------------
    def tela_dashboard_admin(self):
        self.limpar_tela()
        tk.Label(self.root, text=f"Olá, {self.usuario_logado['nome']} (Administrador)", font=("Arial", 16)).pack(pady=20)
        tk.Button(self.root, text="Gerenciar Produtos", command=self.tela_gerenciar_produtos).pack(pady=5)
        tk.Button(self.root, text="Gerenciar Pedidos", command=self.tela_gerenciar_pedidos).pack(pady=5)
        tk.Button(self.root, text="Relatórios Financeiros", command=self.tela_relatorios).pack(pady=5)
        tk.Button(self.root, text="Sair", command=self.tela_boas_vindas).pack(pady=20)

    # ----------------------------
    # Tela 10 - Produtos (CRUD)
    # ----------------------------
    def tela_gerenciar_produtos(self):
        self.limpar_tela()
        tk.Label(self.root, text="Gerenciar Produtos", font=("Arial", 16)).pack(pady=20)

        tree = ttk.Treeview(self.root, columns=("ID","Nome","Preço"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Nome", text="Nome")
        tree.heading("Preço", text="Preço")
        tree.pack(fill="both", expand=True)

        conn = conectar()
        c = conn.cursor()
        c.execute("SELECT * FROM produtos")
        for row in c.fetchall():
            tree.insert("", "end", values=row)
        conn.close()

        tk.Label(self.root, text="Nome:").pack()
        nome_entry = tk.Entry(self.root)
        nome_entry.pack()

        tk.Label(self.root, text="Preço:").pack()
        preco_entry = tk.Entry(self.root)
        preco_entry.pack()

        def adicionar():
            conn = conectar()
            c = conn.cursor()
            c.execute("INSERT INTO produtos (nome, preco) VALUES (%s,%s)", 
                      (nome_entry.get(), float(preco_entry.get())))
            conn.commit()
            conn.close()
            messagebox.showinfo("Sucesso", "Produto adicionado!")
            self.tela_gerenciar_produtos()

        tk.Button(self.root, text="Adicionar Produto", command=adicionar).pack(pady=5)
        tk.Button(self.root, text="Voltar", command=self.tela_dashboard_admin).pack(pady=10)

    # ----------------------------
    # Tela 11 - Pedidos (Admin)
    # ----------------------------
    def tela_gerenciar_pedidos(self):
        self.limpar_tela()
        tk.Label(self.root, text="Gerenciar Pedidos", font=("Arial", 16)).pack(pady=20)

        tree = ttk.Treeview(self.root, columns=("ID","Cliente","Total","Status"), show="headings")
        tree.heading("ID", text="Pedido")
        tree.heading("Cliente", text="Cliente")
        tree.heading("Total", text="Total")
        tree.heading("Status", text="Status")
        tree.pack(fill="both", expand=True)

        conn = conectar()
        c = conn.cursor()
        c.execute("""SELECT p.id, u.nome, p.total, p.status 
                     FROM pedidos p JOIN usuarios u ON p.usuario_id=u.id""")
        for row in c.fetchall():
            tree.insert("", "end", values=row)
        conn.close()

        tk.Button(self.root, text="Voltar", command=self.tela_dashboard_admin).pack(pady=10)

    # ----------------------------
    # Tela 12 - Relatórios
    # ----------------------------
    def tela_relatorios(self):
        self.limpar_tela()
        tk.Label(self.root, text="Relatórios Financeiros", font=("Arial", 16)).pack(pady=20)

        conn = conectar()
        c = conn.cursor()
        c.execute("SELECT SUM(total) FROM pedidos")
        total_vendas = c.fetchone()[0] or 0
        conn.close()

        tk.Label(self.root, text=f"💰 Total de Vendas: R$ {total_vendas:.2f}", font=("Arial",14)).pack(pady=20)
        tk.Button(self.root, text="Voltar", command=self.tela_dashboard_admin).pack(pady=10)

    # ----------------------------
    # Utilitário
    # ----------------------------
    def limpar_tela(self):
        for widget in self.root.winfo_children():
            widget.destroy()

# ============================
# MAIN
# ============================
if __name__ == "__main__":
    inserir_produtos_iniciais()
    root = tk.Tk()
    app = LanchoneteApp(root)
    root.mainloop()
