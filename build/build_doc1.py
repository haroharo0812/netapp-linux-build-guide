# -*- coding: utf-8 -*-
"""文書1: Linux サーバー／NetApp ONTAP 構築・設定・運用手順書"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'content'))

from docxbuild import DocBuilder  # noqa: E402
import part1_linux, part2_ontap_build, part3_connect, part4_ops, part5_ops2  # noqa: E402

OUT = os.path.join(os.path.dirname(HERE),
                   'Linuxサーバー_NetApp構築設定運用手順書_v1.0.docx')


def main():
    b = DocBuilder(
        title='Linux サーバー／NetApp ONTAP 構築・設定・運用手順書',
        subtitle='Red Hat Enterprise Linux 10 と ONTAP 9 による\n'
                 '共有ストレージ基盤の構築から定常運用まで',
        doc_no='NA-LNX-2026-001',
        version='1.0',
        date='2026年9月22日',
        author='インフラ構築担当',
        classification='社外秘',
    )
    b.cover(extra_rows=[
        ('対象製品', 'NetApp ONTAP 9.16.1 以降 / RHEL 10 系'),
        ('構成', '全4部 35章'),
    ])
    b.revision_table([
        ['1.0', '2026-09-22', 'インフラ構築担当', '初版作成'],
    ])
    b.start_body_section()
    b.toc()

    # --- 本編の構成説明
    b.plain_heading('本書の構成', size=16)
    b.table(
        ['部', '章', '内容', '主な読者'],
        [
            ['第1部', '第1章〜第9章', 'Linux サーバーの設計・構築・初期設定',
             '構築担当者'],
            ['第2部', '第10章〜第19章', 'NetApp ONTAP の設計・構築・プロビジョニング',
             '構築担当者'],
            ['第3部', '第20章〜第24章',
             'Linux サーバーと ONTAP の接続（NFS / iSCSI / NVMe-oF）',
             '構築担当者'],
            ['第4部', '第25章〜第35章', '監視・データ保護・性能管理・障害対応・自動化',
             '運用担当者'],
        ],
        widths=[8, 16, 52, 24], caption='表0-1　本書の構成',
        align_center_cols=[0, 1])
    b.note('各章の手順は、上から順に実行することを前提に記述している。'
           '既存環境への適用や部分的な作業では、'
           '前提条件（第1章）と該当章の冒頭を確認してから着手すること。')

    part1_linux.build(b)
    part2_ontap_build.build(b)
    part3_connect.build(b)
    part4_ops.build(b)
    part5_ops2.build(b)

    b.save(OUT)
    print('saved:', OUT)
    print('headings:', b.heading_count)


if __name__ == '__main__':
    main()
