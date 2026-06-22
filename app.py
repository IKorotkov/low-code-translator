import streamlit as st

st.set_page_config(page_title="Flowchart-to-Code", layout="wide", initial_sidebar_state="expanded")

if 'blocks' not in st.session_state:
    st.session_state.blocks = []

# --- Логика генерации кода ---
def generate_code(blocks, lang):
    if not blocks:
        return "// Добавьте блоки алгоритма..."

    code_lines = []
    
    if lang == "Python":
        code_lines.append("# Автоматически сгенерированный код на Python\n")
        for i, b in enumerate(blocks):
            code_lines.append(f"# Шаг {i+1}: {b['type']}")
            if b['type'] == 'Ввод данных':
                vars_list = [v.strip() for v in b['value'].split(',')]
                code_lines.append(f"print('Введите значения для: {b['value']}')")
                for var in vars_list:
                    code_lines.append(f"{var} = float(input('{var} = '))")
            elif b['type'] == 'Процесс (Вычисление)':
                code_lines.append(b['value'])
            elif b['type'] == 'Вывод данных':
                code_lines.append(f"print('Результат: ', {b['value']})")
            code_lines.append("")
            
    elif lang == "JavaScript":
        code_lines.append("// Автоматически сгенерированный код на JavaScript\n")
        for i, b in enumerate(blocks):
            code_lines.append(f"// Шаг {i+1}: {b['type']}")
            if b['type'] == 'Ввод данных':
                vars_list = [v.strip() for v in b['value'].split(',')]
                for var in vars_list:
                    code_lines.append(f"let {var} = parseFloat(prompt('Введите {var}:'));")
            elif b['type'] == 'Процесс (Вычисление)':
                code_lines.append(f"let {b['value']};" if "=" not in b['value'] else f"{b['value']};")
            elif b['type'] == 'Вывод данных':
                code_lines.append(f"console.log('Результат: ', {b['value']});")
                code_lines.append(f"alert('Результат: ' + {b['value']});")
            code_lines.append("")
            
    elif lang == "C++":
        code_lines.append("// Автоматически сгенерированный код на C++")
        code_lines.append("#include <iostream>")
        code_lines.append("using namespace std;\n")
        code_lines.append("int main() {")
        for i, b in enumerate(blocks):
            code_lines.append(f"    // Шаг {i+1}: {b['type']}")
            if b['type'] == 'Ввод данных':
                vars_list = [v.strip() for v in b['value'].split(',')]
                for var in vars_list:
                    code_lines.append(f"    double {var};")
                code_lines.append(f"    cout << \"Введите значения ({b['value']}): \";")
                cin_str = " >> ".join(vars_list)
                code_lines.append(f"    cin >> {cin_str};")
            elif b['type'] == 'Процесс (Вычисление)':
                code_lines.append(f"    double {b['value']};" if "=" not in b['value'] else f"    {b['value']};")
            elif b['type'] == 'Вывод данных':
                code_lines.append(f"    cout << \"Результат: \" << {b['value']} << endl;")
            code_lines.append("")
        code_lines.append("    return 0;")
        code_lines.append("}")

    return "\n".join(code_lines)

# --- Логика генерации блок-схемы (DOT язык для Graphviz) ---
def generate_dot_string(blocks):
    dot = ["digraph Flowchart {"]
    dot.append('  node [fontname="sans-serif", shape="box", style="filled", fillcolor="#f8f9fa", color="#ced4da"];')
    dot.append('  edge [fontname="sans-serif", color="#6c757d"];')
    dot.append('  Start [label="Начало", shape="oval", fillcolor="#d1e7dd", color="#198754"];')
    
    if not blocks:
        dot.append('  End [label="Конец", shape="oval", fillcolor="#f8d7da", color="#dc3545"];')
        dot.append('  Start -> End;')
    else:
        prev = "Start"
        for i, b in enumerate(blocks):
            curr = f"Step_{i}"
            shape = "box"
            if b['type'] in ["Ввод данных", "Вывод данных"]:
                shape = "parallelogram"
                fillcolor = "#fff3cd" # Желтоватый для ввода/вывода
            else:
                fillcolor = "#cfe2ff" # Синеватый для процесса
                
            label = f"{b['type']}\\n{b['value']}"
            dot.append(f'  {curr} [label="{label}", shape="{shape}", fillcolor="{fillcolor}"];')
            dot.append(f'  {prev} -> {curr};')
            prev = curr
            
        dot.append('  End [label="Конец", shape="oval", fillcolor="#f8d7da", color="#dc3545"];')
        dot.append(f'  {prev} -> End;')
        
    dot.append("}")
    return "\n".join(dot)

# --- Боковое меню ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/8297/8297437.png", width=80)
    st.title("Настройки")
    target_lang = st.selectbox("🌐 Выберите язык кода:", ["Python", "JavaScript", "C++"])
    st.markdown("---")
    if st.button("🗑️ Очистить проект", use_container_width=True):
        st.session_state.blocks = []
        st.rerun()
    st.markdown("---")
    st.caption("Версия приложения: 2.0 (Pro)")
    st.caption("Разработано для отчета по практике")

# --- Основной интерфейс ---
st.title("🔀 Flowchart-to-Code Converter")
st.markdown("Визуальный конструктор для автоматической генерации исходного кода из линейных алгоритмов.")

col_left, col_right = st.columns([1, 1.5], gap="large")

with col_left:
    st.subheader("1. Структура алгоритма")
    
    with st.form("add_block_form", clear_on_submit=True):
        block_type = st.selectbox("Тип блока:", ["Ввод данных", "Процесс (Вычисление)", "Вывод данных"])
        block_value = st.text_input("Параметры (например: a, b или c = a + b):")
        submitted = st.form_submit_button("➕ Добавить в схему", use_container_width=True)
        
        if submitted and block_value:
            st.session_state.blocks.append({"type": block_type, "value": block_value})
            st.rerun()
            
    # Отображение списка шагов
    st.write("### Текущие шаги:")
    if not st.session_state.blocks:
        st.info("Алгоритм пуст. Добавьте первый блок.")
    else:
        for i, block in enumerate(st.session_state.blocks):
            icon = "📥" if "Ввод" in block['type'] else "⚙️" if "Процесс" in block['type'] else "📤"
            st.markdown(f"**{i+1}. {icon} {block['type']}** <br> `{block['value']}`", unsafe_allow_html=True)

with col_right:
    st.subheader("2. Результат генерации")
    
    tab1, tab2 = st.tabs(["💻 Исходный код", "📊 Блок-схема"])
    
    with tab1:
        final_code = generate_code(st.session_state.blocks, target_lang)
        st.code(final_code, language=target_lang.lower().replace("c++", "cpp"))
        
        # Настройка расширения файла для скачивания
        ext_map = {"Python": "py", "JavaScript": "js", "C++": "cpp"}
        file_ext = ext_map[target_lang]
        
        st.download_button(
            label=f"💾 Скачать файл .{file_ext}",
            data=final_code,
            file_name=f"generated_code.{file_ext}",
            mime="text/plain",
            use_container_width=True
        )
        
    with tab2:
        st.markdown("Автоматически сгенерированная графическая схема:")
        dot_string = generate_dot_string(st.session_state.blocks)
        st.graphviz_chart(dot_string)
