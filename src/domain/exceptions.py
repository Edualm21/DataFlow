class DomainError(Exception):
    pass


class FileNotFoundError(DomainError):
    def __init__(self, file_id: str):
        super().__init__(f"Arquivo não encontrado: {file_id}")
        self.file_id = file_id


class UnsupportedFormatError(DomainError):
    def __init__(self, fmt: str):
        super().__init__(f"Formato não suportado: {fmt}")
        self.format = fmt


class FileValidationError(DomainError):
    def __init__(self, filename: str, reason: str):
        super().__init__(f"Validação falhou para '{filename}': {reason}")
        self.filename = filename
        self.reason = reason


class ConversionError(DomainError):
    def __init__(self, source_format: str, target_format: str, reason: str):
        super().__init__(f"Erro ao converter {source_format} → {target_format}: {reason}")
        self.source_format = source_format
        self.target_format = target_format
        self.reason = reason


class JobNotFoundError(DomainError):
    def __init__(self, job_id: str):
        super().__init__(f"Job não encontrado: {job_id}")
        self.job_id = job_id
