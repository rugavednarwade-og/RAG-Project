# AI Video Assistant – Meeting Intelligence & RAG

## Description

AI Video Assistant is a Python-based application designed to analyse video and audio content, particularly meetings, using Artificial Intelligence and Large Language Models.

The application accepts YouTube URLs or local video/audio file paths, processes the audio, converts speech into text, generates summaries, extracts important information, and allows users to interact with their meeting content through a Retrieval-Augmented Generation (RAG) chatbot.

The project provides two interfaces:
- **Streamlit Web Interface:** An interactive dashboard with a modern UI, pipeline status indicators, analysis results, and an integrated chatbot.
- **Command-Line Interface (CLI):** A terminal-based version that performs the same analysis and allows users to chat with their meeting transcripts.

The main objective of this project is to combine audio processing, transcription, LLM-based information extraction, summarisation, and RAG into a single AI-powered application.

## Features

- Accepts YouTube URLs and local file paths.
- Processes audio and divides it into manageable chunks.
- Transcribes audio into text.
- Supports English and Hinglish transcription options.
- Automatically generates meeting titles.
- Generates summaries of meeting content.
- Extracts important action items.
- Identifies key decisions made during meetings.
- Extracts open questions from conversations.
- Builds a RAG pipeline using meeting transcripts.
- Allows users to ask questions about their meetings.
- Maintains conversational chat history.
- Provides both CLI and Streamlit interfaces.
- Displays real-time pipeline progress through the Streamlit sidebar.

## Technologies & Libraries Used

- **Python** – Main programming language.
- **Streamlit** – Builds the interactive web application.
- **LangChain** – Helps build LLM-based processing and RAG workflows.
- **LLMs** – Used for summarisation, title generation, information extraction, and question answering.
- **RAG (Retrieval-Augmented Generation)** – Enables question answering based on meeting transcripts.
- **Audio Processing** – Processes audio inputs before transcription.
- **Python-dotenv** – Loads environment variables.
- **Time** – Handles execution delays.

## Application Workflow

The application follows a multi-stage processing pipeline:

1. **Input:** User provides a YouTube URL or local audio/video file path.
2. **Audio Processing:** Extracts and processes audio into manageable chunks.
3. **Transcription:** Converts audio chunks into text.
4. **Title Generation:** Generates a meaningful title based on the transcript.
5. **Summarisation:** Creates a concise summary of the meeting.
6. **Information Extraction:** Extracts action items, key decisions, and open questions.
7. **RAG Pipeline:** Builds a retrieval-based question-answering system using the transcript.
8. **Chat Interface:** Allows users to ask questions and
