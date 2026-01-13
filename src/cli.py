#!/usr/bin/env python3
from __future__ import annotations
import re
from pathlib import Path
from typing import List

import click
from pypdf import PdfWriter


def natural_key(name: str):
    """사람 기준 자연 정렬: 숫자 구간은 int로 비교."""
    return [int(t) if t.isdigit() else t.lower() for t in re.findall(r"\d+|\D+", name)]


def find_pdfs(folder: Path, pattern: str, output_path: Path) -> List[Path]:
    files = [p for p in folder.glob(pattern) if p.is_file()]
    # 출력 파일이 폴더 안에 있는 경우(= CWD가 folder일 때) 목록에서 제외
    files = [p for p in files if p.resolve() != output_path.resolve()]
    files.sort(key=lambda p: natural_key(p.name))
    return files


@click.command(context_settings={"help_option_names": ["-h", "--help"]})
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("-p", "--pattern", default="*.pdf", show_default=True,
              help="대상 파일 패턴 (예: *.pdf, *.PDF, 0*.pdf)")
@click.option("--dry-run", is_flag=True, help="실제로 병합하지 않고 순서만 출력")
@click.option("-f", "--force", is_flag=True, help="동일 이름의 출력 파일이 있어도 덮어쓰기")
def main(folder: Path, pattern: str, dry_run: bool, force: bool):
    """
    FOLDER 내 PDF를 파일명(자연 정렬) 순서로 병합하여
    현재 작업 디렉터리(CWD)에 FOLDERNAME.pdf 로 저장합니다.
    """
    folder = folder.resolve()
    out_name = f"{folder.name}.pdf"
    output_path = Path.cwd() / out_name  # ✅ 현재 경로에 저장

    pdfs = find_pdfs(folder, pattern, output_path)

    if not pdfs:
        click.secho(f"병합할 PDF가 없습니다: {folder} (패턴: {pattern})", fg="red")
        raise SystemExit(1)

    click.echo(f"[대상 폴더] {folder}")
    click.echo(f"[출력 파일] {output_path}")
    click.echo("[합칠 순서]")
    for i, p in enumerate(pdfs, 1):
        click.echo(f"  {i:2d}. {p.name}")

    if dry_run:
        click.secho("\n미리보기만 수행했습니다 (--dry-run).", fg="yellow")
        raise SystemExit(0)

    if output_path.exists() and not force:
        click.secho(f"\n출력 파일이 이미 존재합니다: {output_path} (덮어쓰려면 --force)", fg="red")
        raise SystemExit(1)

    writer = PdfWriter()
    try:
        for p in pdfs:
            writer.append(str(p))
        writer.write(str(output_path))
    except Exception as e:
        click.secho(f"\n병합 실패: {e}", fg="red")
        raise SystemExit(1)
    finally:
        try:
            writer.close()
        except Exception:
            pass

    click.secho(f"\n완료: {output_path}", fg="green")


if __name__ == "__main__":
    main()
