# 🌡️ Pipeline de Dados IoT — Temperatura com Docker & PostgreSQL

> Projeto desenvolvido para a disciplina **Disruptive Architectures: IoT, Big Data e IA**

---

## 📌 Descrição

Pipeline completo para ingestão, armazenamento e visualização de dados de sensores de temperatura IoT. Os dados são lidos de um arquivo CSV (Kaggle), processados com Python/Pandas, armazenados em PostgreSQL (via Docker) e visualizados em um dashboard interativo com Streamlit + Plotly.

---

## 🛠️ Tecnologias Utilizadas

| Tecnologia | Versão | Função |
|---|---|---|
| Python | 3.10+ | Processamento e orquestração |
| Docker | 24+ | Container do banco de dados |
| PostgreSQL | 15 | Armazenamento dos dados |
| SQLAlchemy | 2.0+ | ORM / conexão com banco |
| Pandas | 2.0+ | Leitura e transformação do CSV |
| Streamlit | 1.35+ | Dashboard interativo |
| Plotly | 5.20+ | Gráficos interativos |

---

## 📁 Estrutura do Projeto

```
iot-pipeline/
├── src/
│   ├── ingest.py        # Script de ingestão: lê CSV e insere no PostgreSQL
│   └── dashboard.py     # Dashboard Streamlit
├── sql/
│   └── views.sql        # Definição das 3 views SQL
├── data/
│   └── IOT-temp.csv     # Dataset do Kaggle (adicione aqui)
├── docs/                # Capturas de tela e documentação extra
├── docker-compose.yml   # Configuração do container PostgreSQL
├── requirements.txt     # Dependências Python
└── README.md
```

---

## 🚀 Como Executar

### 1. Clonar o repositório

```bash
git clone https://github.com/SEU_USUARIO/iot-pipeline.git
cd iot-pipeline
```

### 2. Baixar o dataset

Acesse o link abaixo e salve o arquivo CSV na pasta `/data`:  
🔗 [Kaggle – Temperature Readings IoT Devices](https://www.kaggle.com/datasets/atulanandjha/temperature-readings-iot-devices)

Renomeie o arquivo para `IOT-temp.csv`.

### 3. Criar ambiente virtual e instalar dependências

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

pip install -r requirements.txt
```

### 4. Subir o container PostgreSQL com Docker

```bash
docker-compose up -d
```

Verifique se está rodando:

```bash
docker ps
```

### 5. Executar o pipeline de ingestão

```bash
python src/ingest.py
```

O script irá:
- Criar a tabela `temperature_readings`
- Inserir todos os registros do CSV
- Criar as 3 views SQL

### 6. Executar o dashboard

```bash
streamlit run src/dashboard.py
```

Acesse em: `http://localhost:8501`

---

## 🗄️ Views SQL

### View 1 — `avg_temp_por_dispositivo`

```sql
CREATE OR REPLACE VIEW avg_temp_por_dispositivo AS
SELECT
    device_id,
    out_in,
    ROUND(AVG(temperature)::NUMERIC, 2) AS avg_temp,
    COUNT(*) AS total_leituras
FROM temperature_readings
GROUP BY device_id, out_in
ORDER BY avg_temp DESC;
```

**Propósito:** Compara a temperatura média de cada sensor, separando leituras internas e externas. Identifica dispositivos com comportamento térmico discrepante.

---

### View 2 — `leituras_por_hora`

```sql
CREATE OR REPLACE VIEW leituras_por_hora AS
SELECT
    EXTRACT(HOUR FROM noted_date)::INT AS hora,
    COUNT(*) AS contagem,
    ROUND(AVG(temperature)::NUMERIC, 2) AS avg_temp
FROM temperature_readings
WHERE noted_date IS NOT NULL
GROUP BY hora
ORDER BY hora;
```

**Propósito:** Detecta padrões circadianos — horários de pico de atividade dos sensores e variação de temperatura ao longo das 24 horas. Útil para otimizar coletas e definir janelas de alerta.

---

### View 3 — `temp_max_min_por_dia`

```sql
CREATE OR REPLACE VIEW temp_max_min_por_dia AS
SELECT
    noted_date::DATE AS data,
    ROUND(MAX(temperature)::NUMERIC, 2) AS temp_max,
    ROUND(MIN(temperature)::NUMERIC, 2) AS temp_min,
    ROUND(AVG(temperature)::NUMERIC, 2) AS temp_media
FROM temperature_readings
WHERE noted_date IS NOT NULL
GROUP BY noted_date::DATE
ORDER BY data;
```

**Propósito:** Série temporal diária para identificar tendências, sazonalidade e anomalias. Dias com grande diferença entre máxima e mínima podem indicar falhas de sensor ou eventos climáticos relevantes.

---

## 💡 Principais Insights

1. **Variação interna vs. externa:** Sensores externos registram maior amplitude térmica ao longo do dia, enquanto os internos mantêm valores mais estáveis — indicando eficiência de climatização.

2. **Padrão horário:** O pico de temperatura tende a ocorrer entre 12h e 15h, seguido de queda gradual, compatível com ciclos solares.

3. **Anomalias detectáveis:** Dias com amplitude (máx − mín) superior a 15°C podem indicar falha de sensor ou evento climático extremo, úteis para criar alertas automáticos.

4. **Aplicação prática:** Em ambientes de data center, hospitais ou frigoríficos, esse pipeline permitiria detectar violações de temperatura em tempo real e acionar alertas preventivos.

---

## 🔧 Comandos Git Utilizados

```bash
git init
git config --global user.name "Seu Nome"
git config --global user.email "seu@email.com"
git add .
git commit -m "Projeto inicial: Pipeline de Dados IoT"
git remote add origin https://github.com/SEU_USUARIO/iot-pipeline.git
git push -u origin main
```

---

## 📸 Screenshots do Dashboard

> *(Adicione capturas de tela na pasta `/docs` após executar o dashboard)*

---

## 📄 Licença

MIT License — livre para uso acadêmico e profissional.
# disruptive-architectures-iot-big-data-fecaf
