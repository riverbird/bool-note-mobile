from enum import Enum


class NoteType(Enum):
    """
    笔记类型
    """
    TextNote = 0
    CodeNote = 1
    MarkdownNote = 2
    MemoNote = 3
    RichNote = 4
    ExcelNote = 5
    OutlineNote = 6
    DrawNote = 7
    DiagramNote = 8
    PDFNote = 9
    TimelineNote = 10