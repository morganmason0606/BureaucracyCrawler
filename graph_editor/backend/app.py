from flask import Flask, request, jsonify
from flask_cors import CORS


from dotenv import load_dotenv
# from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from basic import Extractor
import os

load_dotenv()

app = Flask(__name__)
CORS(app)


# Pydantic model for process description
class ProcessDescription(BaseModel):
    """basic structure for documenting a process, its steps, and its prerequisites"""
    process: str = Field(description="name of the process we are trying to complete")
    description_of_steps: list[str] = Field(description="ordered list of steps to complete process")
    list_of_prerequisites: list[str] = Field(description="list of prerequisite steps that must be completed before this process can be completed")
    comments: str = Field(description="requests for additional information")

def get_pdf_data(file_path):
    return PyPDFLoader(file_path).load()

# Simple ping endpoint for connectivity testing
@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({'message': 'pong'})

llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
extractor = Extractor(model=llm)
chain = extractor.get_chain()

@app.route('/extract', methods=['POST'])
def extract_process():
    # Accept both JSON and multipart form data
    if request.content_type and request.content_type.startswith('multipart/form-data'):
        process = request.form.get('process')
        file = request.files.get('file')
        
        if not process or not file:
            return jsonify({'error': 'Missing process or file'}), 400
        # Save uploaded PDF to a temp file
        temp_path = os.path.join('temp', file.filename)
        os.makedirs('temp', exist_ok=True)
        file.save(temp_path)
        
        try:
            print("error below")
            pdf_data = get_pdf_data(temp_path)
            print('here')
            result = chain.invoke({"process": process, "documents": pdf_data})
            os.remove(temp_path)
            return jsonify(result.__dict__)
        except Exception as e:
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return jsonify({'error': "file received, but error: "+str(e)}), 500
    
    else:
        data = request.json
        process = data.get('process')
        file_path = data.get('file_path')
        if not process or not file_path:
            return jsonify({'error': 'Missing process or file_path'}), 400
        try:
            pdf_data = get_pdf_data(file_path)
            result = chain.invoke({"process": process, "documents": pdf_data})
            return jsonify(result.__dict__)
        except Exception as e:
            return jsonify({'error': "no file found: "+str(e)}), 500

@app.route('/')
def index():
    return "BureaucracyCrawler API is running. Use POST /extract with 'process' and 'file_path'."

if __name__ == '__main__':
    app.run(debug=True)
