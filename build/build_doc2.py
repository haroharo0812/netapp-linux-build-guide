# -*- coding: utf-8 -*-
"""文書2: WSL 学習環境構築ガイド"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'content'))

from docxbuild import DocBuilder  # noqa: E402
import wsl_part1, wsl_part2       # noqa: E402

OUT = os.path.join(os.path.dirname(HERE),
                   'WSL学習環境_NetApp学習ガイド_v1.1.docx')


def main():
    b = DocBuilder(
        title='WSL 学習環境構築・NetApp 学習ガイド',
        subtitle='Windows 11 の WSL2 上に Linux 学習環境を構築し\n'
                 'NetApp ONTAP の技能を習得する',
        doc_no='NA-WSL-2026-001',
        version='1.1',
        date='2026年9月22日',
        author='インフラ構築担当',
        classification='社内限',
    )
    b.cover(extra_rows=[
        ('検証環境', 'Windows 11 Pro 10.0.26300\nWSL 2.7.14.0 / カーネル 6.18.33.2'),
        ('関連文書', 'NA-LNX-2026-001（本番手順書）'),
    ])
    b.revision_table([
        ['1.0', '2026-09-22', 'インフラ構築担当',
         '初版作成（WSL 2.4.11.0 / カーネル 5.15.167.4 での実測値を反映）'],
        ['1.1', '2026-09-22', 'インフラ構築担当',
         'WSL 2.7.14.0 / カーネル 6.18.33.2 への更新に伴い実測を全面的に取り直し。'
         'iSCSI・NVMe-oF・マルチパス・NFSv4.2 の可否が反転したため、'
         '第1章・第3章・第8章・第9章を改訂。'
         '第12章を「カスタムカーネル構築」から'
         '「WSL 内での iSCSI／NVMe-oF 実習」へ全面改稿（旧内容は付録に収録）。'
         '第14章に SAN の週を追加（8 週→9 週）。第15章・第16章に実測項目を追加'],
    ])
    b.start_body_section()
    b.toc()

    b.plain_heading('本書の構成', size=16)
    b.table(
        ['章', '内容', 'ONTAP 実機の要否'],
        [
            ['第1章〜第3章', '目的、WSL の基礎、本端末の実測環境', '不要'],
            ['第4章〜第7章', 'WSL の導入・設定・運用と Linux 基礎演習', '不要'],
            ['第8章', 'WSL で NetApp をどこまで扱えるかの可否判定', '不要'],
            ['第9章', '演習A：NFS クライアントとして ONTAP へ接続', '必要'],
            ['第10章', '演習B：WSL 内に NFS サーバーを立てる', '不要'],
            ['第11章', '演習C：ONTAP の管理・自動化ホストにする', '必要'],
            ['第12章', '演習D：WSL 内で iSCSI / NVMe-oF を実習する', '不要'],
            ['第13章', '演習E：ONTAP Simulator / Select の可否判定', '―'],
            ['第14章〜第16章', '学習ロードマップ、トラブルシューティング、出典', '―'],
        ],
        widths=[16, 62, 22], caption='表0-1　本書の構成',
        align_center_cols=[0, 2])
    b.note('第1章から順に読むことを前提としている。'
           '特に第3章（本端末の実測環境）と第8章（可否判定）は、'
           '以降のすべての判断の根拠になるため飛ばさないこと。'
           'WSL のバージョンによって結論が変わるため、'
           '演習の前に第3章リスト3-3 で自分の環境を確認すること。')

    wsl_part1.build(b)
    wsl_part2.build(b)

    b.save(OUT)
    print('saved:', OUT)
    print('headings:', b.heading_count)


if __name__ == '__main__':
    main()
