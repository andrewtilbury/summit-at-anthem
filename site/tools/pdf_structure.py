"""Author a one-page PDF structure tree alongside PyMuPDF's drawing operations."""
from contextlib import contextmanager

import fitz


class SheetTags:
    def __init__(self, page):
        self.page = page
        self.elements = []
        self.active = False

    @contextmanager
    def group(self, role, alt=None):
        if self.active:
            yield
            return
        page = self.page
        start = len(page.get_contents())
        previous = set(page.annot_xrefs()) if role == 'Link' else set()
        self.active = True
        try:
            yield
        finally:
            self.active = False
        streams = page.get_contents()[start:]
        annotations = set(page.annot_xrefs()) - previous if role == 'Link' else set()
        if not streams or (role == 'Link' and len(annotations) != 1):
            raise ValueError(f'Missing PDF content for {role}')
        self.elements.append((role, alt, streams, [item[0] for item in annotations]))

    def finish(self, language):
        page = self.page
        doc = page.parent

        def ref(x):
            return f'{x} 0 R'

        root, document, tree = [doc.get_new_xref() for _ in range(3)]
        leaves = []
        parent_entries = []
        marked = set()
        for mcid, (role, alt, streams, annotations) in enumerate(self.elements):
            leaf = doc.get_new_xref()
            leaves.append(ref(leaf))
            marked.update(streams)
            first, last = streams[0], streams[-1]
            doc.update_stream(first, f'/{role} <</MCID {mcid}>> BDC\n'.encode() + doc.xref_stream(first))
            doc.update_stream(last, doc.xref_stream(last) + b'\nEMC')
            kids = [str(mcid)]
            for annot in annotations:
                key = len(parent_entries) + 1
                doc.xref_set_key(annot, 'StructParent', str(key))
                parent_entries.append(f'{key} {ref(leaf)}')
                kids.append(f'<< /Type /OBJR /Obj {ref(annot)} /Pg {ref(page.xref)} >>')
            description = '/Alt <FEFF' + alt.encode('utf-16-be').hex() + '>' if alt else ''
            doc.update_object(leaf, f"<< /Type /StructElem /S /{role} /P {ref(document)} /Pg {ref(page.xref)} /K [{' '.join(kids)}] {description} >>")
        for stream in set(page.get_contents()) - marked:
            doc.update_stream(stream, b'/Artifact BMC\n' + doc.xref_stream(stream) + b'\nEMC')
        children = ' '.join(leaves)
        doc.update_object(document, f'<< /Type /StructElem /S /Document /P {ref(root)} /K [{children}] >>')
        doc.update_object(tree, f"<< /Nums [0 [{children}] {' '.join(parent_entries)}] >>")
        doc.update_object(root, f'<< /Type /StructTreeRoot /K [{ref(document)}] /ParentTree {ref(tree)} /ParentTreeNextKey {len(parent_entries)+1} >>')
        catalog = doc.pdf_catalog()
        doc.xref_set_key(catalog, 'StructTreeRoot', ref(root))
        doc.xref_set_key(catalog, 'MarkInfo', '<< /Marked true >>')
        doc.xref_set_key(catalog, 'Lang', fitz.get_pdf_str(language))
        doc.xref_set_key(catalog, 'ViewerPreferences', '<< /DisplayDocTitle true >>')
        doc.xref_set_key(page.xref, 'StructParents', '0')
        doc.xref_set_key(page.xref, 'Tabs', '/S')
