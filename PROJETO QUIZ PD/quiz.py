#ANANDA SANTOS PACIENCIA
#LORENA BACELAR OLIVEIRA
#ADIVAN PAIXAO PEREIRA
#MARCOS VINICIUS FLORES SANTANA
#RICKELME CIANO DA SILVA SANTOS
#-----------------------------------------------------------------------------------------------------------------------

import time
import os
from io import BytesIO
from kivy.app import App
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.floatlayout import FloatLayout
from kivy.core.window import Window
from kivy.uix.behaviors import ButtonBehavior
from kivy.core.image import Image as CoreImage
from kivy.clock import Clock

#-----------------------------------------------------------------------------------------------------------------------
# CLASSE DE BOTÃO COM IMAGEM DE FUNDO

class BotaoImagem(ButtonBehavior, FloatLayout): # Classe para criar botões com imagem de fundo
    def __init__(self, botao_normal='botao1.png', botao_press='botao1_press.png', **kwargs): #Inicializa o botão com imagens de estado normal e pressionado, além de outros componentnes
        super().__init__(**kwargs) 
        self.botao_normal = botao_normal # Imagem do botão no estado normal
        self.botao_press = botao_press # Imagem do botão no estado pressionado

        self.imagem = Image( # Cria a imagem que será usada como fundo do botão
            source=self.botao_normal, # Define a imagem inicial como a do estado normal
            allow_stretch=True, # Permite que a imagem se estique para preencher o botão
            keep_ratio=False, # Não mantém a proporção da imagem
            size_hint=(1, 1), # Define o tamanho do botão para preencher todo o espaço disponível
            pos_hint={'center_x': 0.5, 'center_y': 0.5} # Posiciona o botão no centro do layout
        )
        self.add_widget(self.imagem) # Adiciona a imagem ao botão

    def on_press(self): # Método chamado quando o botão é pressionado
        self.imagem.source = self.botao_press # Muda a imagem do botão para o estado pressionado

    def on_release(self): # Método chamado quando o botão é solto
        self.imagem.source = self.botao_normal # Muda a imagem do botão de volta para o estado normal

#-----------------------------------------------------------------------------------------------------------------------
# CLASSE PARA EXIBIR O GIF DO PLANO DE FUNDO

class GifAnimado(Image):
    def __init__(self, caminho_gif, max_frames=30, **kwargs): # Inicializa a classe com o caminho do GIF e o número máximo de frames
        super().__init__(**kwargs) 
        self.allow_stretch = True # Permite que o gif se estique para preencher o espaço disponível
        self.keep_ratio = False # Não mantém a proporção do gif
        self.size_hint = (1, 1) # Define o tamanho do gif para preencher todo o espaço disponível
        self.pos_hint = {'center_x': 0.5, 'center_y': 0.5} # Posiciona o gif no centro do layout
        self.disabled = True # Desabilita a interação com o gif

        with open(caminho_gif, 'rb') as f: # Abre o arquivo GIF em modo de leitura binária
            dados = f.read() # Lê os dados do arquivo GIF

        self.coreimage = CoreImage(BytesIO(dados), ext='gif') # Cria uma imagem core (frames do GIF para exibição) 
        self.frames = self.coreimage.image.textures[:max_frames] # Extrai os frames do GIF, limitando ao número máximo especificado
        self.frame_atual = 0 # Índice do frame atual
        self.texture = self.frames[0] # Define a imagem inicial como o primeiro frame do GIF
        Clock.schedule_interval(self._proximo_frame, 1 / 6) # Define um intervalo de tempo para atualizar o frame do GIF (6 frames por segundo)

    def _proximo_frame(self, dt): # Método chamado periodicamente para atualizar o frame do GIF
        self.frame_atual = (self.frame_atual + 1) % len(self.frames) # Atualiza o índice do frame atual, voltando ao início se chegar ao final
        self.texture = self.frames[self.frame_atual] # Define a imagem como o frame atual, atualizando a exibição do GIF

#-----------------------------------------------------------------------------------------------------------------------
# LÓGICA DO QUIZ

class Pergunta: # Classe que representa uma pergunta do quiz
    def __init__(self, enunciado, alternativas, correta): # Inicializa a pergunta com o enunciado, as alternativas e a resposta correta
        self.enunciado = enunciado # Texto da pergunta
        self.alternativas = alternativas # Lista de alternativas de resposta
        self.correta = int(correta) # Resposta correta (índice da alternativa correta, começando de 1)

    def verificar(self, resposta): # Método para verificar se a resposta fornecida está correta
        return resposta == self.correta # Retorna True se a resposta estiver correta, False caso contrário

def carregar_perguntas(arquivo): # Função para carregar as perguntas do arquivo
    perguntas = [] # Lista para armazenar as perguntas carregadas

    try: #Tratamento de exceção para tratar problemas na leitura do arquivo
        with open(arquivo, 'r', encoding='utf-8') as arq: # Abre o arquivo de perguntas no modo de leitura e com codificação UTF-8 (para suportar caracteres especiais)
            linhas = [linha.strip() for linha in arq if linha.strip()] # Lê todas as linhas do arquivo, removendo espaços em branco no início e no final, e ignorando linhas vazias
            for i in range(0, len(linhas), 6): # Itera sobre as linhas do arquivo, pulando de 6 em 6 (cada questão ocupa 6 linhas)
                perguntas.append(Pergunta(linhas[i], linhas[i+1:i+5], linhas[i+5])) # Cria uma nova instância de Pergunta com o enunciado, as alternativas e a resposta correta, e adiciona à lista de perguntas
    except FileNotFoundError: #Se o arquivo não for encontrado
        print(f"Erro: Arquivo '{arquivo}' não encontrado.")
    except Exception as e: #Se houver erro no carregamento das perguntas
        print(f"Erro ao carregar perguntas: {e}")
    return perguntas    
    return perguntas

def calcular_pontos(tempo): # Função para calcular a pontuação com base no tempo gasto para responder a pergunta
    if tempo <= 4: return 10   # Se o tempo for menor ou igual a 4 segundos, retorna 10 pontos
    elif tempo <= 6: return 8  # Se o tempo for menor ou igual a 6 segundos, retorna 8 pontos     
    elif tempo <= 8: return 6 # Se o tempo for menor ou igual a 8 segundos, retorna 6 pontos
    elif tempo <= 12: return 2 # Se o tempo for menor ou igual a 12 segundos, retorna 2 pontos
    return 1 # Se o tempo for maior que 12 segundos, retorna 1 ponto

#-----------------------------------------------------------------------------------------------------------------------
# TELA DO QUIZ

class TelaQuiz(FloatLayout): # Classe que representa a tela do quiz, FloatLayout para permitir posicionamento flexível dos widgets
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.gif_fundo = GifAnimado('video_fundo.gif') # Cria uma instância de GifAnimado para exibir o GIF de fundo
        self.add_widget(self.gif_fundo) # Adiciona o GIF de fundo à tela

        self.caixa_tela_inicial = Image( # Cria uma caixa de texto para a tela inicial
            source='caixa_texto.png', # Define a imagem de fundo da caixa
            size_hint=(0.6, 0.6), # Define o tamanho da caixa como 60% da largura e altura da tela
            allow_stretch=True, # Permite que a imagem da caixa se estique para preencher o espaço
            pos_hint={'center_x': 0.5, 'center_y': 0.5} # Posiciona a caixa no centro da tela
        )
        self.add_widget(self.caixa_tela_inicial) # Adiciona a caixa de texto à tela

#-----------------------------------------------------------------------------------------------------------------------
#BOTÕES E LABELS

        self.botao_jogar = BotaoImagem( # Cria o botão "Jogar" com a classe BotaoImagem
            botao_normal='botao1.png', 
            botao_press='botao1_press.png', 
            size_hint=(0.25, 0.13),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )
        self.botao_jogar.bind(on_release=self.iniciar_quiz) # Liga o evento de clique do botão à função iniciar_quiz
        self.add_widget(self.botao_jogar) # Adiciona o botão "Jogar" à tela

        self.botao_instr = BotaoImagem( # Cria o botão "Instruções" com a classe BotaoImagem
            botao_normal='botao2.png',
            botao_press='botao2_press.png',
            size_hint=(0.25, 0.13),
            pos_hint={'center_x': 0.5, 'center_y': 0.35}
        )
        self.botao_instr.bind(on_release=self.instr)
        self.add_widget(self.botao_instr)

        self.caixa_quiz = Image( # Cria uma caixa de texto para o quiz
            source='caixa_vazia.png', 
            size_hint=(0.6, 0.6),
            allow_stretch=True,
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )

        self.label_pergunta = Label( # Cria o texto para exibir a pergunta
            text='', # Inicialmente vazio, será preenchido com a pergunta atual
            font_name='Jersey.ttf', # Define a fonte do texto
            font_size=50, # Define o tamanho da fonte
            halign='center', # Alinha o texto horizontalmente ao centro
            valign='middle', # Alinha o texto verticalmente ao meio
            color=(0.180, 0.106, 0.357, 1), # Define a cor do texto 
            size_hint=(0.3, None), # Define o tamanho do texto como 30% da largura da tela e altura automática
            pos_hint={'center_x': 0.5, 'center_y': 0.7} # Posiciona o texto no centro da tela, um pouco acima do centro
        )
        self.label_pergunta.bind(size=self._atualizar_texto_label) # Liga o a mudança de tamanho do label à função _atualizar_texto_label para ajustar o texto
        Window.bind(size=self._atualizar_texto_label) # Liga a mudança de tamanho da janela à função _atualizar_texto_label para ajustar o texto

        self.label_instr = Label( # Cria o texto para exibir as instruções
            text='',
            font_name='Jersey.ttf',
            font_size=35,
            halign='center',
            valign='top',
            color=(0.180, 0.106, 0.357, 1),
            size_hint=(None, None),
            size=(Window.width * 0.5, Window.height * 0.5), # Define o tamanho do texto como 70% da largura da tela e 50% da altura
            pos_hint={'center_x': 0.5, 'center_y': 0.6} # Posiciona o texto no centro da tela, um pouco acima do centro
        )
        self.label_instr.text_size = self.label_instr.size # Define o tamanho do texto para que ele se ajuste ao tamanho do label


        self.botoes = [] # Lista para armazenar os botões de resposta
        for i in range(4): # Cria 4 botões para as alternativas de resposta
            botao = Button(
                text='', # Inicialmente vazio, será preenchido com a alternativa atual
                background_normal='botao_alt.png', # Define a imagem de fundo do botão
                background_down='botao_alt.png',   # Define a imagem de fundo do botão quando pressionado
                font_name='Jersey.ttf', # Define a fonte do texto do botão
                font_size=35, # Define o tamanho da fonte do texto do botão
                halign='center', # Alinha o texto horizontalmente ao centro
                valign='middle',   # Alinha o texto verticalmente ao meio
                color=(0.180, 0.106, 0.357, 1), # Define a cor do texto do botão
                size_hint=(0.25, 0.09), # Define o tamanho do botão como 25% da largura da tela e 9% da altura
                pos_hint={'center_x': 0.5, 'center_y': 0.6 - i * 0.1} # Posiciona os botões abaixo do texto da pergunta, com espaçamento vertical
            )
            botao.bind(on_release=self.responder) # Liga o clique do botão à função responder
            self.botoes.append(botao) # Adiciona o botão à lista de botões
#-----------------------------------------------------------------------------------------------------------------------
# FUNÇÕES 

# Função para atualizar o tamanho do texto do label da pergunta
    def _atualizar_texto_label(self, *args): 
        self.label_pergunta.text_size = (self.label_pergunta.width, self.label_pergunta.height) # Define o tamanho do texto para que ele se ajuste ao tamanho do label


# Função para iniciar o quiz quando o botão "Jogar" é pressionado
    def iniciar_quiz(self, instance): 
        self.caixa_tela_inicial.opacity = 0 # Esconde a caixa de texto da tela inicial
        self.botao_jogar.opacity = 0 # Esconde o botão "Jogar"
        self.botao_jogar.disabled = True # Desabilita o botão "Jogar"
        self.botao_instr.opacity = 0 # Esconde o botão "Instruções"
        self.botao_instr.disabled = True # Desabilita o botão "Instruções"

        self.add_widget(self.caixa_quiz) # Adiciona a caixa de texto do quiz à tela
        self.add_widget(self.label_pergunta) # Adiciona o label da pergunta à tela

        if self.caixa_quiz not in self.children: # Verifica se a caixa do quiz já está na tela (children é a lista de widgets filhos)
            self.add_widget(self.caixa_quiz) # Adiciona a caixa do quiz à tela se ainda não estiver presente
        self.caixa_quiz.opacity = 1 # Define a opacidade da caixa do quiz para 1 (visível)
        self.caixa_quiz.disabled = False # Habilita a caixa do quiz para interação

        if self.label_pergunta not in self.children: # Verifica se o label da pergunta já está na tela
            self.add_widget(self.label_pergunta) # Adiciona o label da pergunta à tela se ainda não estiver presente
        self.label_pergunta.opacity = 1     # Define a opacidade do label da pergunta para 1 (visível)
        self.label_pergunta.disabled = False # Habilita o label da pergunta para interação

        for botao in self.botoes: # Itera sobre a lista de botões
            self.add_widget(botao) # Adiciona cada botão à tela
            botao.opacity = 1 # Define a opacidade do botão para 1 (visível)
            botao.disabled = False # Habilita o botão para interação

        self.perguntas = carregar_perguntas("quiz.txt") # Carrega as perguntas do arquivo "quiz.txt"
        self.indice = 0   # Índice para rastrear a pergunta atual
        self.pontuacao = 0 # Inicializa a pontuação do quiz
        self.exibir_pergunta() # Exibe a primeira pergunta do quiz


# Função para exibir as instruções quando o botão "Instruções" é pressionado
    def instr(self, instance): 
        if self.caixa_quiz not in self.children: # Verifica se a caixa do quiz já está na tela
            self.add_widget(self.caixa_quiz) # Adiciona a caixa do quiz à tela se ainda não estiver presente
        self.caixa_quiz.opacity = 1 # Define a opacidade da caixa do quiz para 1 (visível)
        self.caixa_quiz.disabled = False # Habilita a caixa do quiz para interação

        if self.label_instr not in self.children: # Verifica se o label de instruções já está na tela
            self.add_widget(self.label_instr) # Adiciona o label de instruções à tela se ainda não estiver presente

        self.label_instr.text = ( # Define o texto das instruções
            '\n' 
            '1. Responda cada pergunta\n'
            '3. O tempo influencia na pontuação.\n'
            '2. Pontuação mínima por acerto: 1.\n'
            '4. Pontuação máxima por questão: 10.\n'
            '5. Boa sorte!'
        )
        self.label_instr.opacity = 1 # Define a opacidade do label de instruções para 1 (visível)
        self.label_instr.disabled = False  # Habilita o label de instruções para interação
        self.label_instr.text_size = self.label_instr.size # Define o tamanho do texto para que ele se ajuste ao tamanho do label


        for botao in self.botoes: # Itera sobre a lista de botões
            if botao in self.children:  # Verifica se o botão já está na tela
                self.remove_widget(botao) # Remove o botão da tela se já estiver presente

        if hasattr(self, 'botao_voltar') and self.botao_voltar in self.children: # Verifica se o botão de voltar já existe e está na tela
            self.remove_widget(self.botao_voltar) # Remove o botão de voltar da tela se já estiver presente

        self.botao_voltar = BotaoImagem( # Cria o botão "Voltar" com a classe BotaoImagem
            botao_normal='botao_voltar.png',
            botao_press='botao_voltar_press.png',
            size_hint=(0.08, 0.1),
            pos_hint={'center_x': 0.6, 'center_y': 0.3}
        )
        self.botao_voltar.bind(on_release=self.voltar_menu) # Liga o evento de clique do botão "Voltar" à função voltar_menu
        self.add_widget(self.botao_voltar) # Adiciona o botão "Voltar" à tela


# Função para voltar ao menu inicial quando o botão "Voltar" é pressionado
    def voltar_menu(self, instance): 
        self.label_pergunta.text = '' # Limpa o texto da pergunta
        self.label_pergunta.opacity = 0 # Define a opacidade do label da pergunta para 0 (invisível)
        self.label_pergunta.disabled = True # Desabilita o label da pergunta para interação

        self.caixa_quiz.opacity = 0 # Define a opacidade da caixa do quiz para 0 (invisível)
        self.caixa_quiz.disabled = True # Desabilita a caixa do quiz para interação

        for botao in self.botoes:   # Itera sobre a lista de botões
            botao.text = '' # Limpa o texto de cada botão
            botao.opacity = 0 # Define a opacidade de cada botão para 0 (invisível)
            botao.disabled = True   # Desabilita cada botão para interação
            if botao in self.children:  # Verifica se o botão já está na tela
                self.remove_widget(botao) # Remove o botão da tela se já estiver presente

        if self.label_pergunta in self.children: # Verifica se o label da pergunta já está na tela
            self.remove_widget(self.label_pergunta) # Remove o label da pergunta da tela se já estiver presente
        if self.caixa_quiz in self.children:    # Verifica se a caixa do quiz já está na tela
            self.remove_widget(self.caixa_quiz)    # Remove a caixa do quiz da tela se já estiver presente

        self.caixa_tela_inicial.opacity = 1 # Define a opacidade da caixa de texto da tela inicial para 1 (visível)
        self.caixa_tela_inicial.disabled = False # Habilita a caixa de texto da tela inicial para interação
        self.botao_jogar.opacity = 1 # Define a opacidade do botão "Jogar" para 1 (visível)
        self.botao_jogar.disabled = False # Habilita o botão "Jogar" para interação
        self.botao_instr.opacity = 1 # Define a opacidade do botão "Instruções" para 1 (visível)
        self.botao_instr.disabled = False # Habilita o botão "Instruções" para interação

        if hasattr(self, 'botao_voltar'): # Verifica se o botão de voltar existe (hasattr verifica se o atributo existe)
            self.botao_voltar.opacity = 0   # Define a opacidade do botão de voltar para 0 (invisível)
            self.botao_voltar.disabled = True # Desabilita o botão de voltar para interação

       
        if  self.label_instr in self.children: # Verifica se o label de instruções já está na tela
            self.remove_widget(self.label_instr) # Remove o label de instruções da tela se já estiver presente
            self.label_instr.text = '' # Limpa o texto do label de instruções
            self.label_instr.opacity = 0 # Define a opacidade do label de instruções para 0 (invisível)
            self.label_instr.disabled = True # Desabilita o label de instruções para interação


#Função para exibir a próxima pergunta do quiz
    def exibir_pergunta(self):
        if self.indice >= len(self.perguntas): # Verifica se todas as perguntas já foram respondidas (se o índice é maior ou igual ao número total de perguntas)
            self.label_pergunta.text = f"Quiz finalizado! Sua pontuação: {self.pontuacao}/170 pontos." # Exibe a mensagem de quiz finalizado com a pontuação total
            self.botao_voltar.opacity = 1 # Define a opacidade do botão de voltar para 1 (visível)
            self.botao_voltar.disabled = False # Habilita o botão de voltar para interação

            for botao in self.botoes:   # Itera sobre a lista de botões
                botao.disabled = True # Desabilita cada botão para interação
                botao.opacity = 0 # Define a opacidade de cada botão para 0 (invisível)
            return

        self.pergunta_atual = self.perguntas[self.indice] # Obtém a pergunta atual com base no índice
        self.inicio = time.time() # Registra o tempo de início para calcular a pontuação posteriormente
        self.label_pergunta.text = self.pergunta_atual.enunciado # Define o texto do label da pergunta com o enunciado da pergunta atual

        for i, botao in enumerate(self.botoes): # Itera sobre a lista de botões e seus índices
            botao.text = self.pergunta_atual.alternativas[i] # Define o texto de cada botão com a alternativa correspondente da pergunta atual
            botao.disabled = False # Habilita cada botão para interação
            botao.opacity = 1 # Define a opacidade de cada botão para 1 (visível)

        self.botao_voltar = BotaoImagem( # Cria o botão "Voltar" com a classe BotaoImagem
            botao_normal='botao_voltar.png',
            botao_press='botao_voltar_press.png',
            size_hint=(0.08, 0.1),
            pos_hint={'center_x': 0.6, 'center_y': 0.3},
            opacity=0
        )
        self.botao_voltar.disabled = True # Desabilita o botão "Voltar" inicialmente
        self.botao_voltar.bind(on_release=self.voltar_menu) # Liga o evento de clique do botão "Voltar" à função voltar_menu
        self.add_widget(self.botao_voltar) # Adiciona o botão "Voltar" à tela


# Função para responder à pergunta quando um botão é pressionado

    def responder(self, instance):  #recebe o botão pressionado como parâmetro

        try:
            for botao in self.botoes: # Itera sobre a lista de botões
                botao.disabled = True # Desabilita todos os botões para evitar múltiplas respostas
            resposta = self.botoes.index(instance) + 1 # Obtém o índice do botão pressionado e adiciona 1 para corresponder ao formato da resposta correta (começando de 1)
            tempo = time.time() - self.inicio # Calcula o tempo gasto para responder a pergunta subtraindo o tempo atual do tempo de início

            if self.pergunta_atual.verificar(resposta): # Verifica se a resposta fornecida está correta
                self.pontuacao += calcular_pontos(tempo) # Calcula os pontos com base no tempo gasto e adiciona à pontuação total
            self.indice += 1 # Incrementa o índice para a próxima pergunta
            Clock.schedule_once(lambda dt: self.exibir_pergunta(), 0.2) # Agenda a exibição da próxima pergunta após um pequeno atraso (0.2 segundos) 
       
        except Exception as e: #Se houver erro de processamento da resposta
            print(f"Erro ao processar a resposta: {e}")

#----------------------------------------------------------------------------------------------------------------------------------------
# EXECUÇÃO DO APP

class QuizApp(App):
    def build(self):
        return TelaQuiz()

if __name__ == '__main__':
    QuizApp().run()
