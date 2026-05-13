import os
import streamlit as st
from dotenv import load_dotenv
import openai

load_dotenv()
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

st.set_page_config(page_title='Study Assistant', page_icon='🧠', layout='wide')

if not OPENAI_API_KEY:
    st.warning('Set your OpenAI API key in a `.env` file or environment variable.')
    st.info('Copy `.env.example` to `.env` and add `OPENAI_API_KEY=your_key_here`.')

openai.api_key = OPENAI_API_KEY

if 'notes' not in st.session_state:
    st.session_state.notes = []
    st.session_state.titles = []


# Helper functions

def generate_response(text: str, mode: str) -> str:
    prompt_map = {
        'summarize': (
            'Please summarize the following study note into a concise bullet-point summary, keeping the main ideas clear and easy to review.'
        ),
        'explain': (
            'Explain the following content simply, as if teaching it to a student who is new to the subject. Use short sentences and examples if needed.'
        ),
        'mcqs': (
            'Create 5 multiple-choice questions (with 4 answer options each) based on the following study note. Mark the correct answer clearly and keep questions focused on the important points.'
        ),
        'revision': (
            'Turn the following study note into quick revision notes: short bullet points, key concepts, and memory aids.'
        ),
    }

    prompt = prompt_map.get(mode, prompt_map['summarize'])
    messages = [
        {'role': 'system', 'content': 'You are an educational study assistant that helps students summarize, simplify, create quizzes, and make revision notes.'},
        {'role': 'user', 'content': f'{prompt}\n\n{text}'}
    ]

    try:
        response = openai.ChatCompletion.create(
            model='gpt-3.5-turbo',
            messages=messages,
            temperature=0.7,
            max_tokens=500,
        )
        return response.choices[0].message.content.strip()
    except Exception as exc:
        return f'Error generating response: {exc}'

st.title('🧠 Study Assistant')

with st.expander('How this works', expanded=False):
    st.write(
        'Write or paste your study material, save notes, then use the tools to summarize, simplify, create MCQs, or make quick revision notes.'
    )

with st.form('note_form'):
    title = st.text_input('Note title', value='')
    text = st.text_area('Enter note text', height=220)
    save = st.form_submit_button('Save note')

if save:
    if not text.strip():
        st.error('Enter note content before saving.')
    else:
        note_title = title.strip() or f'Note {len(st.session_state.notes) + 1}'
        st.session_state.notes.append(text.strip())
        st.session_state.titles.append(note_title)
        st.success(f'Saved note: {note_title}')

if st.session_state.notes:
    selected_index = st.selectbox('Choose a saved note', options=list(range(len(st.session_state.notes))), format_func=lambda i: st.session_state.titles[i])
    note_text = st.session_state.notes[selected_index]

    col1, col2 = st.columns([1, 1])
    with col1:
        if st.button('Summarize note'):
            st.session_state.output = 'Generating summary...'
            st.session_state.output = generate_response(note_text, 'summarize')

        if st.button('Explain simply'):
            st.session_state.output = 'Generating simple explanation...'
            st.session_state.output = generate_response(note_text, 'explain')

    with col2:
        if st.button('Generate MCQs'):
            st.session_state.output = 'Generating MCQs...'
            st.session_state.output = generate_response(note_text, 'mcqs')

        if st.button('Quick revision notes'):
            st.session_state.output = 'Generating revision notes...'
            st.session_state.output = generate_response(note_text, 'revision')

    if st.button('Delete selected note'):
        deleted_title = st.session_state.titles.pop(selected_index)
        st.session_state.notes.pop(selected_index)
        st.success(f'Deleted note: {deleted_title}')
        if 'output' in st.session_state:
            del st.session_state.output

    st.markdown('---')
    st.subheader('Note preview')
    st.write(note_text)

    if 'output' in st.session_state:
        st.markdown('---')
        st.subheader('AI result')
        st.write(st.session_state.output)

else:
    st.info('Save a note to begin using the Study Assistant tools.')
