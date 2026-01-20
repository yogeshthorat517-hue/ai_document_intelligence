from ai_service.pipeline import run_ai_pipeline

def process_document(document):
    return run_ai_pipeline(document.file.path)
