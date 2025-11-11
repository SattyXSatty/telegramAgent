from pydantic import BaseModel, Field
from typing import List, Optional

# Input/Output models for tools

class AddInput(BaseModel):
    a: int
    b: int

class AddOutput(BaseModel):
    result: int

class SqrtInput(BaseModel):
    a: int

class SqrtOutput(BaseModel):
    result: float

class StringsToIntsInput(BaseModel):
    string: str

class StringsToIntsOutput(BaseModel):
    ascii_values: List[int]

class ExpSumInput(BaseModel):
    int_list: List[int] = Field(alias="numbers")

class ExpSumOutput(BaseModel):
    result: float

class PythonCodeInput(BaseModel):
    code: str

class PythonCodeOutput(BaseModel):
    result: str

class UrlInput(BaseModel):
    url: str

class FilePathInput(BaseModel):
    file_path: str

class MarkdownInput(BaseModel):
    text: str

class MarkdownOutput(BaseModel):
    markdown: str

class ChunkListOutput(BaseModel):
    chunks: List[str]

class ShellCommandInput(BaseModel):
    command: str

# Google Workspace models
class CreateSheetInput(BaseModel):
    title: str
    data: List[List[str]]

class CreateSheetOutput(BaseModel):
    spreadsheet_id: str
    spreadsheet_url: str
    message: str

class SendEmailInput(BaseModel):
    to: str
    subject: str
    body: str
    spreadsheet_url: Optional[str] = None

class SendEmailOutput(BaseModel):
    message_id: str
    message: str

class CreateAndEmailSheetInput(BaseModel):
    title: str
    data: List[List[str]]
    to_email: str
    subject: str
    body: str

class CreateAndEmailSheetOutput(BaseModel):
    spreadsheet_id: str
    spreadsheet_url: str
    message_id: str
    message: str


