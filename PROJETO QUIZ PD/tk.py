import tkinter as tk
from tkinter import messagebox
import time

# Classe Pergunta
class Pergunta:
    def __init__(self, enunciado, alternativas, correta):
        self.enunciado = enunciado
        self.alternativas = alternativas
        self.correta = int(correta)

    def verificar(self, resposta):
        return resposta == self.correta

# Função para carregar perguntas do arquivo quiz.txt
def carregar_perguntas(arquivo):
    perguntas = []
    try:
        with open(arquivo, 'r', encoding='utf-8') as arq:
            linhas = [linha.strip() for linha in arq if linha.strip()]
            for i in range(0, len(linhas), 6):
                enunciado = linhas[i]
                alternativas = linhas[i+1:i+5]
                correta = linhas[i+5]
                perguntas.append(Pergunta(enunciado, alternativas, correta))
    except FileNotFoundError:
        messagebox.showerror("Erro", f"Arquivo '{arquivo}' não encontrado.")
        exit(1)
    return perguntas

# Função para calcular pontuação com base no tempo
def calcular_pontos(tempo):
    if tempo <= 4:
        return 10
    elif tempo <= 6:
        return 8
    elif tempo <= 8:
        return 6
    elif tempo <= 12:
        return 2
    else:
        return 1

class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Jogo de Quiz")
        self.geometry("600x400")
        self.resizable(False, False)
        self.perguntas = []
        self.indice = 0
        self.pontuacao = 0
        self.inicio = 0

        self.menu_inicial()

    def menu_inicial(self):
        self.limpar_tela()

        tk.Label(self, text="JOGO DE QUIZ", font=("Arial", 24)).pack(pady=40)

        btn_jogar = tk.Button(self, text="Jogar", width=20, height=2, command=self.iniciar_quiz)
        btn_jogar.pack(pady=10)

        btn_instr = tk.Button(self, text="Instruções", width=20, height=2, command=self.mostrar_instrucoes)
        btn_instr.pack(pady=10)

        btn_sair = tk.Button(self, text="Sair", width=20, height=2, command=self.destroy)
        btn_sair.pack(pady=10)

    def mostrar_instrucoes(self):
        self.limpar_tela()
        texto = (
            "Instruções:\n\n"
            "1. Responda cada pergunta escolhendo o botão da alternativa correta.\n"
            "2. Quanto mais rápido responder, mais pontos ganha.\n"
            "3. Pontuação máxima por acerto: 10 pontos.\n"
            "4. Pontuação mínima por acerto: 1 ponto.\n"
            "5. Boa sorte!"
        )
        lbl = tk.Label(self, text=texto, font=("Arial", 12), justify="left")
        lbl.pack(padx=20, pady=20)

        btn_voltar = tk.Button(self, text="Voltar", command=self.menu_inicial)
        btn_voltar.pack(pady=20)

    def iniciar_quiz(self):
        self.perguntas = carregar_perguntas("quiz.txt")
        self.indice = 0
        self.pontuacao = 0
        self.exibir_pergunta()

    def exibir_pergunta(self):
        self.limpar_tela()

        if self.indice >= len(self.perguntas):
            self.exibir_resultado()
            return

        self.pergunta_atual = self.perguntas[self.indice]

        lbl_pergunta = tk.Label(self, text=self.pergunta_atual.enunciado, font=("Arial", 16), wraplength=580)
        lbl_pergunta.pack(pady=30)

        self.inicio = time.time()

        self.botoes_alternativas = []
        for i, alt in enumerate(self.pergunta_atual.alternativas, start=1):
            btn = tk.Button(self, text=alt, width=50, height=2,
                            command=lambda resp=i: self.responder(resp))
            btn.pack(pady=5)
            self.botoes_alternativas.append(btn)

    def responder(self, resposta):
        tempo = time.time() - self.inicio
        acertou = self.pergunta_atual.verificar(resposta)
        if acertou:
            pontos = calcular_pontos(tempo)
            self.pontuacao += pontos
            messagebox.showinfo("Correto!", f"Você acertou! Ganhou {pontos} pontos.")
        else:
            messagebox.showinfo("Errado!", "Resposta incorreta.")

        self.indice += 1
        self.exibir_pergunta()

    def exibir_resultado(self):
        self.limpar_tela()
        texto = f"Fim do quiz!\nSua pontuação total foi: {self.pontuacao} pontos."
        lbl = tk.Label(self, text=texto, font=("Arial", 18))
        lbl.pack(pady=80)

        btn_menu = tk.Button(self, text="Voltar ao Menu", width=20, height=2, command=self.menu_inicial)
        btn_menu.pack(pady=10)

        btn_sair = tk.Button(self, text="Sair", width=20, height=2, command=self.destroy)
        btn_sair.pack(pady=10)

    def limpar_tela(self):
        for widget in self.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()
