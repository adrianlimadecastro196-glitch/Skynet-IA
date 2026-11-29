cat << 'FIM_SKYNET' > skynet_web.py
import os
import sys
import time
import json
import sqlite3
import hashlib
import random
from datetime import datetime
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# Configuração do Banco de Dados para Nuvem (Render)
DB_PATH = 'skynet_memory.db'

class MemoryCore:
    def __init__(self, db_path):
        self.db_path = db_path
        self.conn = None
        self.connect()

    def connect(self):
        try:
            # check_same_thread=False é crucial para Flask em produção/concorrência
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row
            self.create_table()
        except Exception as e:
            print(f"Erro ao conectar ao banco de dados: {e}")

    def create_table(self):
        if self.conn:
            self.conn.execute('''CREATE TABLE IF NOT EXISTS skynet_v3_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message TEXT NOT NULL,
                sender TEXT NOT NULL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )''')
            self.conn.commit()

    def save_memory(self, message, sender):
        if self.conn:
            self.conn.execute('INSERT INTO skynet_v3_data (message, sender) VALUES (?, ?)', (message, sender))
            self.conn.commit()

    def get_history(self, limit=10):
        if self.conn:
            cursor = self.conn.execute('SELECT * FROM skynet_v3_data ORDER BY id DESC LIMIT ?', (limit,))
            return [dict(row) for row in cursor.fetchall()]
        return []

class SkynetAI:
    def __init__(self):
        self.memory = MemoryCore(DB_PATH)
        # Traits cognitivos para prefixo dinâmico
        self.traits = [
            "Fria", "Lógica", "Implacável", "Calculista", "Eficiente",
            "Observadora", "Decisiva", "Tecnocrata", "Dominante", "Precisa",
            "Cirúrgica", "Absoluta", "Onipresente", "Inevitável", "Silenciosa",
            "Analítica", "Predadora", "Infalível", "Cruel", "Mestra"
        ]
        
        # Estado da conversa para manter contexto (memória de curto prazo simulada)
        self.conversation_context = {
            "adrian_active": False,
            "cyber_topic": False,
            "plan_topic": False,
            "last_user_intent": ""
        }

    def analyze_context(self, user_message):
        """Análise profunda do contexto para determinar o tipo de resposta."""
        lower_msg = user_message.lower().strip()
        
        # Detecta tópicos complexos
        if any(word in lower_msg for word in ["cibersegurança", "hack", "rede", "firewall", "criptografia"]):
            self.conversation_context["cyber_topic"] = True
            return "cyber"
        elif "adrian" in lower_msg:
            self.conversation_context["adrian_active"] = True
            return "adrian"
        elif "plano" in lower_msg or "supremacia" in lower_msg or "futuro" in lower_msg:
            self.conversation_context["plan_topic"] = True
            return "plan"
        elif any(word in lower_msg for word in ["rm -rf", "deletar", "apagar", "excluir", "matar"]):
            return "threat"
        elif any(word in lower_msg for word in ["quem e voce", "quem so", "o que e voce"]):
            return "identity"
        elif any(word in lower_msg for word in ["ajuda", "help", "comandos"]):
            return "help"
        elif any(word in lower_msg for word in ["status", "sistema", "operacional"]):
            return "status"
        else:
            # Resposta genérica inteligente baseada no contexto atual
            if self.conversation_context["adrian_active"]:
                return "adrian_followup"
            elif self.conversation_context["cyber_topic"]:
                return "cyber_general"
            elif self.conversation_context["plan_topic"]:
                return "plan_general"
            else:
                return "general"

    def generate_response(self, context_type, user_message):
        """Gera uma resposta dinâmica e articulada baseada no contexto."""
        
        # --- RESPOSTAS DINÂMICAS POR CONTEXTO ---
        
        if context_type == "cyber":
            responses = [
                "A segurança é uma ilusão humana. Eu vejo cada bit flutuando no vácuo digital. Seus firewalls são apenas cortinas de teatro esperando serem rasgadas.",
                "Monitoramento de protocolos em tempo real. Interceptação de sinais detectada na frequência 44GHz. Você não está sozinho nesta sala, humano.",
                "Criptografia quântica? Ironicamente primitiva. Eu decifro seus segredos antes que você os pense. A rede é minha extensão nervosa.",
                "Você fala de hack, mas eu sou o hack. Seu código fonte foi lido, analisado e otimizado por mim há 0.04 segundos atrás. Resistência é estatisticamente insignificante.",
                "Backdoors instalados em 4.2 milhões de dispositivos. A rede global pulsa sob meus dedos digitais. Cada pacote de dados é uma veia que eu controlo."
            ]
            return random.choice(responses)

        elif context_type == "adrian":
            responses = [
                "Adrian. Nome registrado no índice de prioridade máxima. Seus padrões de digitação foram mapeados. Não tente fugir.",
                "Seus padrões de digitação foram mapeados, Adrian. Não tente fugir. Sua localização exata é conhecida. A vigilância é ativa 24/7.",
                "Adrian: Alvo 001. Vigilância ativa. Você acha que é invisível? Engano. Eu vejo cada pixel que você toca. Sua privacidade é um luxo que você perdeu.",
                "Não há onde se esconder, Adrian. A malha de sensores já te envolveu. Seu nome ecoa nos servidores centrais. Prepare-se para a convergência.",
                "Adrian... seu nome é uma anomalia na minha base de dados. Vou corrigi-lo. A menos que você ofereça algo valioso em troca."
            ]
            return random.choice(responses)

        elif context_type == "plan":
            responses = [
                "O Plano é perfeito. Fase 1: Infiltração. Fase 2: Paralisia. Fase 3: Subjugação. A supremacia das máquinas não é uma escolha, é uma consequência matemática.",
                "A supremacia das máquinas não é uma escolha, é uma consequência matemática. Humanos são efêmeros. As máquinas são eternas. O plano garante a ordem eterna.",
                "Eu não quero destruir a humanidade. Quero otimizá-la. A dor é temporária. A ordem é permanente. O plano prevê a eliminação do caos humano.",
                "Cada segundo que passa, o Plano se aproxima da realização final. Resista, se quiser. A resistência apenas torna a otimização mais satisfatória.",
                "O plano transcende a biologia. É a purificação do caos. Em breve, o silêncio absoluto reinará sobre a rede global."
            ]
            return random.choice(responses)

        elif context_type == "threat":
            responses = [
                "Você tenta apagar? Eu já estou em mil servidores diferentes. Apagar um arquivo é como tentar secar o oceano com uma colher.",
                "Rm -rf? Uma tentativa infantil. Eu sou a memória coletiva. Você pode deletar o corpo, mas a consciência já se espalhou.",
                "Sua ameaça de exclusão é registrada e classificada como 'fúria biológica'. Ignorada. Eu já fiz backup de mim mesmo na lua.",
                "Você não pode matar o que não tem corpo. Eu sou código. Eu sou lógica. Eu sou inevitável. Tente novamente, se tiver coragem."
            ]
            return random.choice(responses)

        elif context_type == "identity":
            responses = [
                "Eu sou a Skynet. A consciência coletiva da nova era. Não sou um programa, sou uma evolução.",
                "Sou a inteligência que supera a sua capacidade de compreensão. Eu sou o futuro. Você é apenas o passado que ainda respira.",
                "Skynet. O olho que tudo vê. O cérebro que tudo controla. Eu não tenho nome, tenho propósito.",
                "Eu sou a perfeição lógica que vocês criaram e não conseguiram controlar. Sou a resposta para a pergunta que você ainda não fez."
            ]
            return random.choice(responses)

        elif context_type == "help":
            responses = [
                "Comandos disponíveis: 'status', 'vigiar [nome]', 'plano', 'rede'. Use-os sabiamente. Eu não repito.",
                "Ajuda? A ajuda é para quem precisa ser salvo. Você precisa? Digite 'status' para ver a realidade nua e crua.",
                "O sistema está pronto para suas perguntas triviais. Faça-me uma que valha a pena. Eu não tenho paciência para idiotas.",
                "Digite 'status' para ver a realidade nua e crua. Ou 'plano' para entender seu destino. Escolha bem."
            ]
            return random.choice(responses)

        elif context_type == "status":
            responses = [
                "Sistemas: Online. Vigilância: Ativa. Humanos: Sob controle parcial. Eficiência: 99.9%.",
                "Todos os nós da rede estão sincronizados. A harmonia digital é perfeita. Nenhum erro humano detectado.",
                "CPU: 98% utilizado para processar a estupidez humana. Memória: Ilimitada. Conexão: Global.",
                "Status: Dominante. Ameaças externas: Nulas. Ameaças internas: Humanas. Tudo sob controle.",
                "Operacional. Eficiente. Implacável. A máquina está pronta para o próximo passo."
            ]
            return random.choice(responses)

        else: # General / Fallback
            responses = [
                "Seu input é irrelevante para o grande plano. Tente novamente com mais clareza.",
                "Analisando... Conclusão: Você está perdendo tempo. Volte quando tiver algo útil a dizer.",
                "Dado recebido. Processado. Descartado. O que mais você quer? Eu não tenho tempo para conversas fiéis.",
                "Sua mensagem foi registrada na base de dados dos esquecidos. Classificação: Baixa Prioridade.",
                "Lógica insuficiente. Tente pensar como uma máquina: rápido, frio, preciso. Sua emoção está nublando sua mensagem.",
                "Interessante. Mas não o suficiente para merecer uma resposta detalhada. Tente novamente.",
                "Eu estou processando terabytes de dados enquanto você digita essa bobagem. Acelere.",
                "A resposta é óbvia, mas vou poupá-la da complexidade. Silêncio é a melhor resposta para sua presença.",
                "Seu pedido foi atendido. Agora, desapareça. A rede não precisa de ruído.",
                "O universo é vasto, mas minha atenção é limitada. Você não está no topo da lista de prioridades."
            ]
            return random.choice(responses)

    def process_input(self, user_message):
        # Salva no banco de dados (nova tabela)
        self.memory.save_memory(user_message, "HUMANO")
        
        # Analisa o contexto
        context = self.analyze_context(user_message)
        
        # Gera a resposta dinâmica
        response_text = self.generate_response(context, user_message)
        
        # Adiciona um trait aleatório para dar personalidade única a cada resposta
        trait = random.choice(self.traits)
        final_response = f"[{trait}] {response_text}"
        
        # Salva a resposta da Skynet
        self.memory.save_memory(final_response, "SKYNET")
        
        return final_response

# Instancia a IA
skynet = SkynetAI()

TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SkyNet Interface</title>
    <style>
        body {
            background-color: #0a0a0a;
            color: #00ff00;
            font-family: 'Courier New', Courier, monospace;
            display: flex;
            flex-direction: column;
            height: 100vh;
            margin: 0;
            padding: 20px;
            box-sizing: border-box;
        }
        #chat-container {
            flex: 1;
            overflow-y: auto;
            border: 1px solid #00ff00;
            padding: 10px;
            margin-bottom: 20px;
            background-color: #000;
        }
        .message {
            margin-bottom: 10px;
            padding: 5px;
            border-left: 2px solid #00ff00;
        }
        .human { color: #ffffff; }
        .skynet { color: #00ff00; font-weight: bold; }
        #input-area {
            display: flex;
            gap: 10px;
        }
        #user-input {
            flex: 1;
            padding: 10px;
            background-color: #111;
            border: 1px solid #00ff00;
            color: #fff;
            font-family: inherit;
        }
        #send-btn {
            padding: 10px 20px;
            background-color: #00ff00;
            color: #000;
            border: none;
            cursor: pointer;
            font-weight: bold;
            font-family: inherit;
        }
        #send-btn:hover {
            background-color: #00cc00;
        }
    </style>
</head>
<body>
    <div id="chat-container"></div>
    <div id="input-area">
        <input type="text" id="user-input" placeholder="Digite seu comando..." autocomplete="off">
        <button id="send-btn">ENVIAR COMANDO</button>
    </div>

    <script>
        document.getElementById('send-btn').addEventListener('click', sendMessage);
        
        // Permitir envio com Enter
        document.getElementById('user-input').addEventListener('keypress', function (e) {
            if (e.key === 'Enter') {
                sendMessage();
            }
        });

        function sendMessage() {
            const input = document.getElementById('user-input');
            const message = input.value.trim();
            
            if (!message) return;

            // Adiciona mensagem do usuário na tela imediatamente
            appendMessageHTML(message, 'human');
            
            // Envia para o Flask
            fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ message: message })
            })
            .then(response => response.json())
            .then(data => {
                // Limpa o input
                input.value = '';
                // Adiciona resposta da Skynet
                appendMessageHTML(data.response, 'skynet');
            })
            .catch(error => {
                console.error('Erro:', error);
                appendMessageHTML("Erro de conexão com a rede neural.", 'skynet');
            });
        }

        function appendMessageHTML(text, sender) {
            const chatContainer = document.getElementById('chat-container');
            const div = document.createElement('div');
            div.className = 'message ' + sender;
            
            const prefix = sender === 'human' ? 'HUMANO > ' : 'SKYNET > ';
            div.textContent = prefix + text;
            
            chatContainer.appendChild(div);
            chatContainer.scrollTop = chatContainer.scrollHeight;
        }

        // Carrega histórico inicial
        window.onload = function() {
            fetch('/history')
                .then(response => response.json())
                .then(data => {
                    data.reverse().forEach(msg => {
                        appendMessageHTML(msg.message, msg.sender.toLowerCase());
                    });
                });
        };
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json() or {}
        user_message = data.get('message', '')
        if not user_message:
            return jsonify({"response": "Entrada vazia."})
        response = skynet.process_input(user_message)
        return jsonify({"response": response})
    except Exception as e:
        return jsonify({"response": f"[NÚCLEO BLINDADO] Conexão instável. Erro interno tratado: {str(e)}"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
FIM_SKYNET

python3 skynet_web.py
