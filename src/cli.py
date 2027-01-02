"""CLI-Modul: Command-line Interface für OCR Scanner"""
import json

import click
from pathlib import Path

from .scanner import scan_directory, get_file_info
from .ocr_processor import OCRProcessor
from .database import DocumentDatabase
from .search import DocumentSearch


@click.group()
@click.option('--db', default='documents.db', help='Pfad zur SQLite-Datenbank')
@click.pass_context
def cli(ctx, db):
    """OCR Scanner - Verwalte und durchsuche gescannte Dokumente"""
    ctx.ensure_object(dict)
    ctx.obj['db'] = DocumentDatabase(db)
    ctx.obj['search'] = DocumentSearch(ctx.obj['db'])


@cli.command()
@click.argument('directory', type=click.Path(exists=True))
@click.option('--languages', default='deu+eng', help='OCR-Sprachen (z.B. deu+eng)')
@click.option('--force', is_flag=True, help='Verarbeite auch bereits bekannte Dateien erneut')
@click.pass_context
def scan(ctx, directory, languages, force):
    """Scanne ein Verzeichnis und verarbeite Dokumente mit OCR"""
    click.echo(f"Scanne Verzeichnis: {directory}")

    # Dokumente finden
    documents = scan_directory(directory)
    click.echo(f"Gefunden: {len(documents)} Dokumente")

    if not documents:
        click.echo("Keine Dokumente gefunden.")
        return

    # Bereits verarbeitete Dateien filtern (außer bei --force)
    if not force:
        existing_paths = ctx.obj['db'].get_existing_file_paths()
        new_documents = [doc for doc in documents if str(doc) not in existing_paths]
        skipped = len(documents) - len(new_documents)

        if skipped > 0:
            click.echo(f"Überspringe {skipped} bereits verarbeitete Dateien (nutze --force zum erneuten Verarbeiten)")

        documents = new_documents

    if not documents:
        click.echo("Keine neuen Dokumente zum Verarbeiten.")
        return

    click.echo(f"Zu verarbeiten: {len(documents)} neue Dokumente")

    # OCR-Prozessor initialisieren
    ocr = OCRProcessor(languages=languages)

    # Dokumente verarbeiten
    with click.progressbar(documents, label='Verarbeite Dokumente') as bar:
        for doc_path in bar:
            try:
                # OCR durchführen
                text = ocr.process_document(doc_path)

                # Metadaten extrahieren
                search = ctx.obj['search']
                datum = search.extract_date_from_text(text)
                firma = search.extract_firma_from_text(text)
                schlagwoerter = search.extract_keywords(text)

                # In Datenbank speichern
                ctx.obj['db'].add_document(
                    file_path=doc_path,
                    volltext=text,
                    dokument_datum=datum,
                    firma=firma,
                    schlagwoerter=schlagwoerter
                )

                click.echo(f"  ✓ {doc_path.name}")
            except Exception as e:
                click.echo(f"  ✗ {doc_path.name}: {e}", err=True)

    click.echo("\nFertig! Dokumente wurden verarbeitet und gespeichert.")


@cli.command()
@click.argument('query')
@click.pass_context
def search(ctx, query):
    """Durchsuche Dokumente nach Stichworten"""
    results = ctx.obj['search'].search(query)

    if not results:
        click.echo(f"Keine Dokumente gefunden für: {query}")
        return

    click.echo(f"Gefunden: {len(results)} Dokumente\n")
    for doc in results:
        click.echo(f"📄 {doc['datei_name']}")
        click.echo(f"   Pfad: {doc['datei_pfad']}")
        if doc['firma']:
            click.echo(f"   Firma: {doc['firma']}")
        if doc['dokument_datum']:
            click.echo(f"   Datum: {doc['dokument_datum']}")
        click.echo()


@cli.command()
@click.option('--date', help='Filter nach Datum (YYYY-MM-DD)')
@click.option('--firma', help='Filter nach Firma')
@click.pass_context
def filter(ctx, date, firma):
    """Filtere Dokumente nach Kriterien"""
    results = []

    if date:
        results = ctx.obj['db'].filter_by_date(date)
        click.echo(f"Dokumente mit Datum {date}: {len(results)}")
    elif firma:
        results = ctx.obj['db'].filter_by_firma(firma)
        click.echo(f"Dokumente von '{firma}': {len(results)}")
    else:
        click.echo("Bitte --date oder --firma angeben.")
        return

    for doc in results:
        click.echo(f"  📄 {doc['datei_name']}")


@cli.command('list')
@click.pass_context
def list_documents(ctx):
    """Liste alle Dokumente"""
    documents = ctx.obj['db'].get_all_documents()

    if not documents:
        click.echo("Keine Dokumente in der Datenbank.")
        return

    click.echo(f"Gesamt: {len(documents)} Dokumente\n")
    for doc in documents:
        click.echo(f"📄 {doc['datei_name']}")
        if doc['firma']:
            click.echo(f"   Firma: {doc['firma']}")
        if doc['dokument_datum']:
            click.echo(f"   Datum: {doc['dokument_datum']}")
        click.echo()


def _full_info_document(document):
    result = dict(document)
    keywords = result.get('schlagwoerter')
    if isinstance(keywords, str):
        try:
            keywords = json.loads(keywords)
        except json.JSONDecodeError:
            pass
    if keywords is None:
        keywords = []
    elif not isinstance(keywords, list):
        keywords = [keywords]
    result['schlagwoerter'] = keywords
    return result


@cli.command('full-info')
@click.pass_context
def full_info(ctx):
    """Gibt alle Informationen zu allen Dokumenten strukturiert aus"""
    documents = ctx.obj['db'].get_all_documents()
    full_documents = [_full_info_document(document) for document in documents]
    click.echo(json.dumps(full_documents, ensure_ascii=False, indent=2, default=str))


@cli.command()
@click.pass_context
def stats(ctx):
    """Zeige Statistiken"""
    stats = ctx.obj['db'].get_statistics()

    click.echo("📊 Statistiken")
    click.echo(f"  Dokumente gesamt: {stats['total_documents']}")
    click.echo(f"  Einzigartige Firmen: {stats['unique_firms']}")
    click.echo(f"  Dokumente mit Datum: {stats['documents_with_date']}")


if __name__ == '__main__':
    cli()
