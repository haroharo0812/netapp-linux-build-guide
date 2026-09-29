# -*- coding: utf-8 -*-
"""第1部 Linux サーバー構築編（第1章〜第9章）"""


def build(b):
    # ================================================== 第1章
    b.h1('本書の目的・適用範囲・前提')

    b.h2('本書の目的')
    b.para('本書は、企業の基幹業務システムを支える Linux サーバーと、'
           'NetApp ONTAP を搭載した共有ストレージを新規に構築し、接続し、'
           '定常運用に乗せるまでの一連の作業を、実作業者が手順として'
           'そのまま実行できる粒度で記述したものである。')
    b.para('本書は次の3つの読者を想定している。')
    b.bullets([
        '構築担当者 ― OS のインストールからストレージのプロビジョニング、'
        'ホストからのマウント確認までを実施する要員。第1部から第3部を手順書として使用する。',
        '運用担当者 ― 構築完了後に日常点検・監視・障害一次対応・'
        'バージョンアップを担当する要員。第4部を運用手順書として使用する。',
        '設計・レビュー担当者 ― 構成の妥当性を判断し、パラメータ値を決定する要員。'
        '各章冒頭の設計方針と第34章のパラメータシートを使用する。',
    ])

    b.h2('適用範囲')
    b.table(
        ['区分', '本書の対象', '本書の対象外'],
        [
            ['サーバー OS',
             'Red Hat Enterprise Linux 10 系および互換ディストリビューション'
             '（Rocky Linux 10 / AlmaLinux 10）、Ubuntu Server 26.04 LTS',
             'Windows Server、AIX、Solaris、HP-UX、メインフレーム'],
            ['ストレージ',
             'NetApp ONTAP 9.16.1 以降を搭載する AFF / FAS / ASA、'
             'および ONTAP Select（ソフトウェア版）',
             'NetApp E シリーズ（SANtricity）、StorageGRID、'
             'Cloud Volumes ONTAP のクラウド固有手順'],
            ['プロトコル',
             'NFSv3 / NFSv4.1、iSCSI、NVMe/TCP、SMB（概要）、S3（概要）',
             'FC / FCoE のスイッチゾーニング詳細、NFS over RDMA'],
            ['構成形態',
             '2 ノード以上の HA 構成クラスタ、単一ノードクラスタ',
             'MetroCluster（IP / FC）、SnapMirror active sync の詳細設計'],
            ['作業範囲',
             '設計値の決定、初期構築、接続、定常運用、バージョンアップ、一次障害対応',
             'ラック搭載・電源工事・LAN 配線などの物理工事、'
             'データ移行ツールの選定と移行実作業'],
        ],
        widths=[16, 44, 40], caption='表1-1　本書の適用範囲')

    b.h2('前提条件')
    b.para('本書の手順を実行する前に、次の条件がすべて満たされていることを確認する。')
    b.table(
        ['No', '前提条件', '確認方法'],
        [
            ['1', 'サーバー機器およびストレージ機器がラックに搭載され、'
                  '電源・ネットワーク配線が完了していること',
             '物理設置完了報告書'],
            ['2', '管理ネットワーク、データネットワーク、クラスタ相互接続ネットワークの'
                  'IP アドレスが払い出されていること',
             'IP アドレス管理台帳'],
            ['3', 'DNS の正引き・逆引きレコードが登録されていること',
             'dig コマンドによる名前解決確認'],
            ['4', 'NTP サーバーへ到達できること', 'chronyc sources の出力'],
            ['5', 'NetApp サポートサイト（mysupport.netapp.com）のアカウントが'
                  '発行されていること',
             'ライセンスファイル（NLF）のダウンロード可否'],
            ['6', '構成が NetApp Interoperability Matrix Tool（IMT）で'
                  'サポート対象と確認されていること',
             'IMT の検索結果（OS 版数、HBA、ドライバ、ONTAP 版数の組み合わせ）'],
            ['7', '作業用の保守端末からストレージのコンソール（シリアルまたは SP/BMC）へ'
                  '接続できること',
             'コンソールログイン確認'],
        ],
        widths=[6, 54, 40], caption='表1-2　作業開始前の前提条件',
        align_center_cols=[0])

    b.note('前提条件 6 は、障害発生時の NetApp サポート受付可否を左右する。'
           'OS のマイナー版数、HBA ファームウェア、マルチパスドライバの版数まで'
           'IMT で確認した結果を、構成管理台帳に証跡として残すこと。')

    b.h2('用語の定義')
    b.table(
        ['用語', '意味'],
        [
            ['クラスタ', '1〜12 台の ONTAP ノードを 1 つの管理単位にまとめた論理体。'
                         '単一の管理 IP（クラスタ管理 LIF）で操作する。'],
            ['ノード', 'ONTAP が動作するコントローラ 1 台。'
                       '2 台で HA ペアを構成し、相互に引き継ぎを行う。'],
            ['HA ペア', '相互にテイクオーバー可能な 2 ノードの組。'
                        '片系障害時に相手ノードのディスクと LIF を引き継ぐ。'],
            ['ローカル階層（aggregate）',
             '複数の物理ディスクを RAID で束ねた容量プール。'
             'ONTAP 9.11.1 以降の System Manager では「ローカル階層」と表記される。'],
            ['SVM（Storage VM）',
             'ストレージを論理的に分割した仮想サーバー。'
             '固有のボリューム、LIF、プロトコル設定、管理者を持つ。旧称 Vserver。'],
            ['LIF（論理インターフェイス）',
             'IP アドレスまたは WWPN を持つ論理ポート。'
             '物理ポート障害時に他ポートへフェイルオーバーする。'],
            ['FlexVol ボリューム',
             'ローカル階層上に作成する可変長のボリューム。'
             'NAS ではジャンクションパスで名前空間に接続し、SAN では LUN を格納する。'],
            ['FlexGroup ボリューム',
             '複数のローカル階層にまたがる構成要素を単一の名前空間として'
             '提供する大容量ボリューム。'],
            ['Snapshot',
             'ボリュームの特定時点のイメージ。作成は瞬時で、'
             '変更ブロックのみ容量を消費する。'],
            ['SnapMirror',
             'ボリューム単位のレプリケーション機能。'
             '非同期 DR、SnapVault（長期保管）、active sync（同期）の形態がある。'],
            ['AutoSupport',
             'ONTAP がシステム情報を NetApp へ定期送信する機能。'
             '障害の予兆検知とサポート対応の起点となる。'],
            ['ANDU',
             'Automated Nondisruptive Upgrade。'
             '業務を停止せずに ONTAP を更新する自動手順。'],
        ],
        widths=[22, 78], caption='表1-3　本書で使用する主な用語')

    b.h2('作業全体の流れ')
    b.table(
        ['フェーズ', '主な作業', '本書の章', '想定工数（2ノード構成）'],
        [
            ['P1 設計', '構成決定、IP 設計、パラメータシート記入',
             '第2〜3章、第12章', '5〜10 人日'],
            ['P2 Linux 構築', 'OS インストール、初期設定、セキュリティ設定',
             '第4〜9章', 'サーバー 1 台あたり 0.5〜1 人日'],
            ['P3 ONTAP 構築', 'クラスタ作成、ネットワーク、ローカル階層、SVM',
             '第13〜19章', '2〜3 人日'],
            ['P4 接続', 'NFS / iSCSI / NVMe-oF の接続と検証',
             '第20〜24章', 'ホスト 1 台あたり 0.5 人日'],
            ['P5 運用移行', '監視設定、データ保護設定、運用手順の引き渡し',
             '第25〜34章', '3〜5 人日'],
        ],
        widths=[12, 38, 20, 30], caption='表1-4　構築プロジェクトのフェーズ',
        align_center_cols=[0])

    # ================================================== 第2章
    b.h1('Linux ディストリビューションの選定')

    b.h2('選定の観点')
    b.para('NetApp ONTAP と接続する Linux サーバーのディストリビューションは、'
           '次の観点で選定する。機能差よりも「サポートの連鎖が切れないこと」が重要である。')
    b.numbers([
        'NetApp IMT に掲載されていること。掲載がない組み合わせは、'
        '障害時に NetApp がサポートを提供しない。',
        'アプリケーションベンダーの動作保証対象であること。'
        'データベースやミドルウェアの保証 OS が実質的に選定を決める場合が多い。',
        'サポート期間がシステムのライフサイクルを上回ること。'
        '5 年運用なら 7 年以上のサポートがある版を選ぶ。',
        'Linux Host Utilities およびマルチパスドライバが提供されていること。',
        '社内に運用ノウハウがあること。RHEL 系と Debian 系では'
        'パッケージ管理・ネットワーク設定・ファイアウォールの作法が大きく異なる。',
    ])

    b.h2('主要ディストリビューションの比較')
    b.table(
        ['項目', 'RHEL 10', 'Rocky Linux 10 / AlmaLinux 10',
         'Ubuntu Server 26.04 LTS'],
        [
            ['初版リリース', '2025年5月20日', 'Rocky: 2025年6月12日\nAlma: 2025年5月',
             '2026年4月23日'],
            ['最新マイナー版\n（2026年9月時点）', '10.2（2026年5月20日）',
             'Rocky 10.2（2026年5月28日）\nAlma 10.2（2026年5月26日）', '26.04'],
            ['カーネル', '6.12 系', '6.12 系（RHEL 10 と同一）', '7.0 系'],
            ['サポート期間', '10 年（〜2035年5月）＋延長オプション',
             'Rocky: 〜2035年5月\nAlma: セキュリティ〜2035年5月',
             '標準 5 年（〜2031年4月）、Pro で 12 年'],
            ['費用', 'サブスクリプション有償', '無償（商用サポートは第三者提供）',
             '無償（Ubuntu Pro は有償）'],
            ['パッケージ管理', 'dnf / rpm', 'dnf / rpm', 'apt / dpkg'],
            ['ファイアウォール', 'firewalld（nftables バックエンド）', '同左',
             'ufw / nftables'],
            ['強制アクセス制御', 'SELinux（enforcing 既定）', '同左',
             'AppArmor（既定）'],
            ['NetApp Linux Host\nUtilities 8.0 対応', '対応', '対応（RHEL 互換として）',
             '対応（Ubuntu 版パッケージ）'],
            ['主な適用先', '商用 DB、ERP、ベンダー保証必須の業務系',
             '内製アプリ、開発環境、コスト重視の本番系',
             'コンテナ基盤、クラウドネイティブ、AI/ML 基盤'],
        ],
        widths=[16, 26, 30, 28], caption='表2-1　主要ディストリビューションの比較')

    b.note('Rocky Linux と AlmaLinux は RHEL とバイナリ互換だが、'
           'NetApp IMT では「Rocky Linux」「Oracle Linux」など個別に'
           '掲載されている。RHEL の掲載をもって互換ディストリビューションの'
           'サポート対象とみなさないこと。ONTAP Select の KVM ホストとしては'
           'RHEL 8.6〜10.1 および Rocky Linux 8.6〜10.1 が明示的に'
           'サポートされている。')

    b.h2('RHEL 10 系で注意すべき変更点')
    b.para('RHEL 9 以前からの移行時、ストレージ接続まわりで影響が大きい変更は次のとおり。')
    b.table(
        ['変更点', '内容', '構築時の対応'],
        [
            ['iptables の廃止',
             'iptables は nftables のラッパーとして残っていたが、'
             'RHEL 10 では nftables への移行が前提となった。',
             'firewall-cmd（firewalld）または nft コマンドで記述する。'
             'iptables-save 形式の既存ルールは移行が必要。'],
            ['ネットワーク設定の\nkeyfile 化',
             '/etc/sysconfig/network-scripts の ifcfg 形式は廃止され、'
             'NetworkManager の keyfile 形式（/etc/NetworkManager/'
             'system-connections/*.nmconnection）が標準。',
             'nmcli で設定し、ifcfg を手書きしない。'
             '構成管理ツールのテンプレートも更新する。'],
            ['ポスト量子暗号の\n既定有効化',
             'RHEL 10.1 以降、OpenSSL / GnuTLS / NSS / Go を使う通信で'
             'ポスト量子鍵交換が既定で有効。',
             '古い SSH/TLS 実装を持つ機器との接続で失敗する場合、'
             'crypto-policies を調整する。ONTAP 9.18.1 以降は'
             'OpenSSL の PQC アルゴリズムに対応。'],
            ['イメージモード\n（bootc）の追加',
             'OS を OCI コンテナイメージとして管理する方式が追加された。'
             '従来のパッケージモードも継続利用可能。',
             '本書はパッケージモードを前提とする。'
             'イメージモード採用時はストレージ接続設定を'
             'Containerfile に取り込む設計が必要。'],
            ['Wayland 専用化',
             'X.Org サーバーは廃止され Wayland のみ。',
             'サーバー用途では GUI を導入しない（Minimal Install）ため影響は小さい。'],
        ],
        widths=[16, 44, 40], caption='表2-2　RHEL 10 系の主な変更点と対応')

    b.h2('本書の標準構成')
    b.para('以降の章では、次の構成を標準として記述する。'
           '異なるディストリビューションを採用する場合は、'
           'パッケージ名とサービス名を読み替えること。')
    b.table(
        ['項目', '標準値'],
        [
            ['ディストリビューション', 'Red Hat Enterprise Linux 10.2'
                                       '（Rocky Linux 10.2 で読み替え可）'],
            ['インストール方式', 'Minimal Install ＋ 必要パッケージの追加'],
            ['ファイルシステム', 'XFS（/boot を除く）'],
            ['ボリューム管理', 'LVM（/boot、/boot/efi を除く）'],
            ['ネットワーク管理', 'NetworkManager（nmcli）'],
            ['ファイアウォール', 'firewalld（enabled）'],
            ['強制アクセス制御', 'SELinux enforcing（targeted ポリシー）'],
            ['時刻同期', 'chronyd'],
            ['ログ', 'systemd-journald（永続化）＋ rsyslog（集約転送）'],
        ],
        widths=[28, 72], caption='表2-3　本書の標準構成')

    # ================================================== 第3章
    b.h1('Linux サーバーの設計')

    b.h2('ハードウェア要件の確認')
    b.para('ストレージ接続を行うサーバーでは、CPU・メモリに加えて'
           '次の項目を設計時に確定させる。')
    b.table(
        ['項目', '設計観点', '記入例'],
        [
            ['CPU', '仮想化ホストとする場合はコア数に余裕を持たせる。'
                    'NVMe/TCP は TCP 処理で CPU を消費するため、'
                    '高 IOPS 要件では割当を増やす。', '16 コア以上'],
            ['メモリ', 'ページキャッシュに十分な容量を確保する。'
                       'NFS 大量アクセス時はキャッシュ効率が性能を左右する。', '128 GB'],
            ['HBA / NIC', 'FC は HBA（Broadcom/Emulex、Marvell/QLogic）、'
                          'iSCSI・NVMe/TCP は 10GbE 以上の NIC を'
                          '2 枚（冗長）搭載する。', '25GbE × 2、FC 32G × 2'],
            ['ブートディスク', 'OS 用は内蔵ディスクの RAID1 を基本とする。'
                               'SAN ブートは手順が複雑になるため要件がある場合のみ。',
             'SSD 480GB × 2（RAID1）'],
            ['ファームウェア', 'BIOS/UEFI、HBA、NIC のファームウェアを'
                               'IMT が指定する版数に揃える。',
             'IMT 指定版'],
        ],
        widths=[14, 58, 28], caption='表3-1　ハードウェア設計項目')

    b.h2('ディスクパーティション設計')
    b.para('業務サーバーの標準パーティション構成を次に示す。'
           'ログや一時ファイルの増大がルートファイルシステムを圧迫しないよう、'
           '/var と /var/log は必ず分離する。')
    b.table(
        ['マウントポイント', 'サイズ', 'ファイルシステム', 'LVM', '設計意図'],
        [
            ['/boot/efi', '1 GiB', 'FAT32', '不可', 'UEFI ブート用。LVM 不可。'],
            ['/boot', '2 GiB', 'XFS', '不可', 'カーネルと initramfs。'
                                               '複数カーネル保持のため 1GiB では不足しやすい。'],
            ['/', '32 GiB', 'XFS', '可', 'OS 本体。'],
            ['/home', '8 GiB', 'XFS', '可', '一般ユーザー領域。'
                                             '業務データは置かない。'],
            ['/var', '32 GiB', 'XFS', '可', 'パッケージキャッシュ、'
                                             'コンテナイメージ、DB の既定配置先。'],
            ['/var/log', '16 GiB', 'XFS', '可', 'ログ。'
                                                '肥大化を / と分離して隔離する。'],
            ['/var/crash', '＝物理メモリ量', 'XFS', '可',
             'kdump のダンプ出力先。カーネルパニック解析に必須。'],
            ['/tmp', '8 GiB', 'XFS', '可', '一時領域。'
                                           'noexec,nosuid,nodev を付与する。'],
            ['swap', '物理メモリの 1/4〜1/2\n（最大 16 GiB 目安）', 'swap', '可',
             'kdump 併用時は最小限に留める。'],
            ['（業務データ）', '要件による', 'XFS', '可',
             'NetApp の LUN またはローカル階層上のボリュームを割り当てる。'
             '本章のローカルディスクには置かない。'],
        ],
        widths=[16, 16, 12, 8, 48], caption='表3-2　標準パーティション構成',
        align_center_cols=[1, 2, 3])

    b.note('/var/crash を確保しないと kdump が失敗し、'
           'カーネルパニック時に原因解析ができない。'
           'メモリ 128GB のサーバーでは 128GiB を確保するのが原則だが、'
           'makedumpfile の圧縮を前提に物理メモリの 1/4 程度まで'
           '縮小する運用も許容される。縮小する場合は'
           'その旨を設計書に明記すること。')

    b.h2('ネットワーク設計')
    b.para('ストレージ接続サーバーは、用途別にネットワークを分離する。'
           '最低限、管理系とストレージ系は分ける。')
    b.table(
        ['用途', '推奨構成', 'VLAN / サブネット', '備考'],
        [
            ['管理（OS 保守）', '1GbE × 2（Active-Backup ボンディング）',
             '管理 VLAN', 'SSH、監視エージェント、構成管理'],
            ['業務（サービス提供）', '10GbE 以上 × 2（LACP）',
             '業務 VLAN', 'アプリケーション通信'],
            ['ストレージ NFS',
             '10/25GbE × 2（別サブネット × 2 でマルチパス相当）',
             'ストレージ VLAN A / B',
             'NFS は LACP よりも別サブネット 2 系統＋nconnect が扱いやすい'],
            ['ストレージ iSCSI', '10/25GbE × 2（別サブネット × 2）',
             'iSCSI VLAN A / B',
             'ボンディングせず、dm-multipath でパス冗長を取る'],
            ['ストレージ NVMe/TCP', '25GbE 以上 × 2（別サブネット × 2）',
             'NVMe VLAN A / B', 'ネイティブ NVMe マルチパスでパス冗長を取る'],
            ['バックアップ', '10GbE × 1〜2', 'バックアップ VLAN',
             '業務帯域と分離する場合に設置'],
        ],
        widths=[16, 26, 18, 40], caption='表3-3　ネットワーク用途別設計')

    b.note('iSCSI と NVMe/TCP のポートをボンディング（LACP）しないこと。'
           'これらはプロトコル側でマルチパスを持つため、'
           'リンクアグリゲーションと二重にパス冗長を組むと'
           '障害時の切り替え挙動が予測できなくなる。'
           '別サブネットの独立した 2 ポートとして構成する。', kind='warn')

    b.h2('命名規則')
    b.table(
        ['対象', '規則', '例'],
        [
            ['ホスト名', '<用途><連番>.<ドメイン>（小文字、13 文字以内目安）',
             'appsv01.example.local'],
            ['ボンディング', 'bond<連番>', 'bond0'],
            ['VLAN インターフェイス', '<親IF>.<VLAN ID>', 'bond0.120'],
            ['LVM ボリュームグループ', 'vg_<用途>', 'vg_system、vg_data'],
            ['LVM 論理ボリューム', 'lv_<マウントポイント>', 'lv_var、lv_varlog'],
            ['マルチパスエイリアス', 'mpath_<用途>_<連番>', 'mpath_db_01'],
            ['ONTAP SVM', 'svm_<用途>', 'svm_nfs01、svm_san01'],
            ['ONTAP ボリューム', 'vol_<用途>_<連番>', 'vol_appdata_001'],
            ['ONTAP LUN', 'lun_<ホスト>_<用途>_<連番>', 'lun_appsv01_db_01'],
            ['ONTAP LIF', 'lif_<SVM>_<プロトコル>_<ノード>_<連番>',
             'lif_svm_nfs01_n1_01'],
        ],
        widths=[22, 44, 34], caption='表3-4　命名規則の例')

    b.h2('設計パラメータの決定')
    b.para('設計フェーズの成果物として、次の情報を確定させて'
           'パラメータシート（第34章）に記入する。'
           'ここが未確定のまま構築に入ると、後戻りが発生する。')
    b.bullets([
        'ホスト名、IP アドレス、サブネットマスク、デフォルトゲートウェイ、VLAN ID',
        'DNS サーバー、NTP サーバー、プロキシの有無と設定値',
        'タイムゾーン（Asia/Tokyo）、ロケール（ja_JP.UTF-8 または C.UTF-8）',
        'パーティション構成とサイズ',
        'アカウント設計（管理者アカウント、sudo 権限、SSH 公開鍵）',
        '使用プロトコル（NFS / iSCSI / NVMe-oF）と必要な容量・性能要件',
        'バックアップ方式と保存世代',
    ])

    # ================================================== 第4章
    b.h1('OS インストール手順')

    b.h2('インストールメディアの準備')
    b.numbers([
        'ベンダーサイトから ISO イメージをダウンロードする'
        '（RHEL は Red Hat カスタマーポータル、Rocky Linux は rockylinux.org）。',
        'チェックサム（SHA256）を照合し、イメージの完全性を確認する。',
        '物理サーバーでは BMC（iLO / iDRAC / IMM）の仮想メディア機能で'
        'ISO をマウントするか、USB メモリに書き込む。',
    ])
    b.code('''# チェックサムの照合（Linux 作業端末での例）
sha256sum -c rhel-10.2-x86_64-dvd.iso.sha256sum

# USB メディアへの書き込み（デバイス名は必ず lsblk で確認してから）
lsblk
sudo dd if=rhel-10.2-x86_64-dvd.iso of=/dev/sdX bs=4M status=progress oflag=sync''',
           caption='リスト4-1　インストールメディアの準備')

    b.note('dd の出力先デバイスを誤ると作業端末のディスクを破壊する。'
           '必ず lsblk でサイズとモデル名を確認し、'
           'パーティション番号を含まないデバイス名（/dev/sdb など）を指定する。',
           kind='warn')

    b.h2('対話インストールの手順')
    b.table(
        ['No', '画面', '設定値'],
        [
            ['1', '言語選択', '日本語（日本）。'
                              'サーバー用途では English を選び、'
                              'ロケールのみ ja_JP.UTF-8 とする運用も多い。'],
            ['2', '日付と時刻', 'アジア／東京。NTP は後で chrony で設定するため'
                                'ここでは既定のまま。'],
            ['3', 'ソフトウェアの選択', '「最小限のインストール」を選択。'
                                        '追加環境は選択しない。'],
            ['4', 'インストール先',
             '「ストレージの設定」→「カスタム」を選び、'
             '表3-2 のパーティションを LVM で作成する。'],
            ['5', 'KDUMP', '有効。予約メモリは「自動」。'],
            ['6', 'ネットワークとホスト名',
             'ホスト名を入力し、管理 NIC に静的 IP を設定して'
             '「自動接続する」を有効にする。'],
            ['7', 'セキュリティポリシー',
             '社内標準に準拠する SCAP プロファイルがある場合は選択する。'
             '未定なら未適用とし、構築後に oscap で評価する。'],
            ['8', 'root パスワード',
             '設定し、「root アカウントで SSH ログインを許可」は無効にする。'],
            ['9', 'ユーザーの作成',
             '運用管理者アカウントを作成し、'
             '「このユーザーを管理者にする」を有効にする。'],
        ],
        widths=[6, 22, 72], caption='表4-1　対話インストールの設定値',
        align_center_cols=[0])

    b.h2('Kickstart による自動インストール')
    b.para('同一構成のサーバーを複数台構築する場合は Kickstart を使用する。'
           '手順のばらつきを排除でき、再構築時の再現性も確保できる。')
    b.code('''#version=RHEL10
text
eula --agreed
keyboard --xlayouts='jp'
lang ja_JP.UTF-8
timezone Asia/Tokyo --utc

# --- インストールソース ---
url --url="http://repo.example.local/rhel/10.2/BaseOS/x86_64/os/"
repo --name="AppStream" --baseurl="http://repo.example.local/rhel/10.2/AppStream/x86_64/os/"

# --- ネットワーク ---
network --bootproto=static --device=eno1 --ip=192.168.10.31 --netmask=255.255.255.0 \\
        --gateway=192.168.10.1 --nameserver=192.168.10.11,192.168.10.12 \\
        --hostname=appsv01.example.local --activate --onboot=yes

# --- 認証・セキュリティ ---
rootpw --iscrypted $6$....................
user --name=opsadmin --groups=wheel --iscrypted --password=$6$....................
selinux --enforcing
firewall --enabled --service=ssh
authselect select sssd with-mkhomedir --force

# --- ディスク ---
ignoredisk --only-use=sda
clearpart --all --initlabel --drives=sda
part /boot/efi --fstype=efi   --size=1024 --ondisk=sda
part /boot     --fstype=xfs   --size=2048 --ondisk=sda
part pv.01     --size=1       --grow      --ondisk=sda
volgroup vg_system pv.01
logvol /         --vgname=vg_system --name=lv_root    --fstype=xfs  --size=32768
logvol /home     --vgname=vg_system --name=lv_home    --fstype=xfs  --size=8192
logvol /var      --vgname=vg_system --name=lv_var     --fstype=xfs  --size=32768
logvol /var/log  --vgname=vg_system --name=lv_varlog  --fstype=xfs  --size=16384
logvol /var/crash --vgname=vg_system --name=lv_crash  --fstype=xfs  --size=32768
logvol /tmp      --vgname=vg_system --name=lv_tmp     --fstype=xfs  --size=8192
logvol swap      --vgname=vg_system --name=lv_swap    --fstype=swap --size=16384

bootloader --location=mbr --boot-drive=sda --append="crashkernel=auto"

%packages
@^minimal-environment
chrony
nfs-utils
iscsi-initiator-utils
device-mapper-multipath
nvme-cli
sg3_utils
lsof
tuned
sos
bash-completion
-iwl*-firmware
%end

%addon com_redhat_kdump --enable --reserve-mb='auto'
%end

reboot''', caption='リスト4-2　Kickstart 設定ファイル（ks.cfg）の例')

    b.para('Kickstart ファイルは HTTP サーバーに配置し、'
           'ブート時にカーネルパラメータで指定する。')
    b.code('''# UEFI ブートメニューでカーネル行に追記
inst.ks=http://repo.example.local/ks/appsv.cfg''',
           caption='リスト4-3　Kickstart ファイルの指定')

    b.note('rootpw / user の --iscrypted に渡すハッシュは '
           '「openssl passwd -6」または「python3 -c \'import crypt; '
           'print(crypt.crypt("パスワード", crypt.mksalt(crypt.METHOD_SHA512)))\'」'
           'で生成する。Kickstart ファイルは平文パスワードを含めず、'
           'HTTP サーバー上のアクセス権も構築用ネットワークに限定する。')

    b.h2('インストール後の初回確認')
    b.code('''# 版数・カーネル
cat /etc/os-release
uname -r

# ディスク構成
lsblk
df -hT
vgs; lvs

# SELinux / firewalld
getenforce
systemctl is-enabled firewalld

# 時刻
timedatectl

# 起動時エラーの有無
journalctl -p err -b --no-pager | head -50''',
           caption='リスト4-4　インストール直後の確認コマンド')

    # ================================================== 第5章
    b.h1('OS 初期設定')

    b.h2('ネットワーク設定（nmcli）')
    b.para('RHEL 10 では NetworkManager の keyfile 形式が標準である。'
           'ifcfg ファイルを手書きせず、nmcli で設定する。')

    b.h3('ボンディング（管理系）')
    b.code('''# ボンドインターフェイスの作成（Active-Backup）
nmcli connection add type bond ifname bond0 con-name bond0 \\
  bond.options "mode=active-backup,miimon=100,primary=eno1"

# スレーブの追加
nmcli connection add type ethernet ifname eno1 master bond0 con-name bond0-eno1
nmcli connection add type ethernet ifname eno2 master bond0 con-name bond0-eno2

# IP 設定
nmcli connection modify bond0 \\
  ipv4.addresses 192.168.10.31/24 \\
  ipv4.gateway 192.168.10.1 \\
  ipv4.dns "192.168.10.11 192.168.10.12" \\
  ipv4.dns-search example.local \\
  ipv4.method manual \\
  ipv6.method disabled \\
  connection.autoconnect yes

nmcli connection up bond0
nmcli device status''',
           caption='リスト5-1　管理系ボンディングの設定')

    b.h3('ストレージ用インターフェイス（冗長化せず 2 系統）')
    b.code('''# iSCSI / NVMe-oF 用：ボンディングせず独立した 2 ポートとする
nmcli connection add type ethernet ifname ens1f0 con-name stor-a \\
  ipv4.addresses 192.168.20.31/24 ipv4.method manual ipv6.method disabled \\
  ethernet.mtu 9000 connection.autoconnect yes

nmcli connection add type ethernet ifname ens1f1 con-name stor-b \\
  ipv4.addresses 192.168.21.31/24 ipv4.method manual ipv6.method disabled \\
  ethernet.mtu 9000 connection.autoconnect yes

nmcli connection up stor-a
nmcli connection up stor-b

# MTU 9000 の疎通確認（フラグメントさせずに送る）
ping -M do -s 8972 -c 3 192.168.20.28''',
           caption='リスト5-2　ストレージ用インターフェイスの設定')

    b.note('ジャンボフレーム（MTU 9000）は、ホスト・スイッチ・'
           'ストレージの 3 者すべてで有効にしないと通信が成立しない。'
           '「ping -M do -s 8972」が通ることを必ず確認する。'
           '8972 は 9000 から IP ヘッダ 20 バイトと ICMP ヘッダ 8 バイトを'
           '引いた値である。なお ONTAP のクラスタ相互接続スイッチは'
           'MTU 9000 が必須である。')

    b.h2('ホスト名と名前解決')
    b.code('''hostnamectl set-hostname appsv01.example.local

# /etc/hosts にストレージの LIF を登録（DNS 障害時の保険）
cat >> /etc/hosts <<'EOF'
192.168.20.28   svm-nfs01-lif01
192.168.20.29   svm-nfs01-lif02
192.168.10.20   cluster1-mgmt
EOF

# 正引き・逆引きの確認
dig +short appsv01.example.local
dig +short -x 192.168.10.31''',
           caption='リスト5-3　ホスト名と名前解決の設定')

    b.h2('時刻同期（chrony）')
    b.para('ストレージと Linux ホストの時刻ずれは、'
           'Kerberos 認証の失敗、SMB 接続エラー、'
           'ログの相関分析の困難さを招く。ONTAP クラスタと'
           '同じ NTP サーバーを参照させること。')
    b.code('''# /etc/chrony.conf
sed -i '/^pool /d; /^server /d' /etc/chrony.conf
cat >> /etc/chrony.conf <<'EOF'
server ntp1.example.local iburst
server ntp2.example.local iburst
EOF

systemctl enable --now chronyd
chronyc sources -v
chronyc tracking
timedatectl set-timezone Asia/Tokyo''',
           caption='リスト5-4　chrony の設定')

    b.h2('リポジトリとパッケージ更新')
    b.code('''# RHEL：サブスクリプション登録
subscription-manager register --username <user> --password <pass>
subscription-manager attach --auto
subscription-manager repos --list-enabled

# Rocky Linux：社内ミラーを使う場合
sed -i 's|^mirrorlist=|#mirrorlist=|g; s|^#baseurl=http://dl.rockylinux.org|baseurl=http://repo.example.local|g' \\
  /etc/yum.repos.d/rocky*.repo

# 更新とキャッシュ
dnf clean all
dnf check-update
dnf -y update
dnf -y install nfs-utils iscsi-initiator-utils device-mapper-multipath \\
               nvme-cli sg3_utils lsof tuned sos bash-completion

# 更新後にカーネルが変わった場合は再起動
needs-restarting -r || reboot''',
           caption='リスト5-5　リポジトリ設定とパッケージ更新')

    b.h2('カーネルパラメータとチューニングプロファイル')
    b.code('''# tuned プロファイルの適用（仮想化ゲストなら virtual-guest）
dnf -y install tuned
systemctl enable --now tuned
tuned-adm list
tuned-adm profile throughput-performance
tuned-adm active

# ストレージ接続向けの sysctl（例）
cat > /etc/sysctl.d/90-storage.conf <<'EOF'
# TCP バッファ（10/25GbE + NFS/iSCSI/NVMe-TCP 向け）
net.core.rmem_max = 16777216
net.core.wmem_max = 16777216
net.ipv4.tcp_rmem = 4096 262144 16777216
net.ipv4.tcp_wmem = 4096 262144 16777216
net.core.netdev_max_backlog = 30000
# ダーティページ（大量書き込み時のストール抑制）
vm.dirty_ratio = 20
vm.dirty_background_ratio = 5
EOF
sysctl --system''',
           caption='リスト5-6　チューニング設定')

    b.note('sysctl の値は環境ごとに検証が必要である。'
           'ここに示した値は 10/25GbE の一般的な出発点であり、'
           '本番適用前に第24章の性能ベースライン取得で'
           '変更前後を比較すること。')

    # ================================================== 第6章
    b.h1('セキュリティ設定')

    b.h2('SELinux')
    b.para('SELinux は enforcing のまま運用する。'
           'アプリケーションが動かないという理由で permissive にするのではなく、'
           'ブール値またはポリシーモジュールで個別に許可する。')
    b.code('''getenforce                      # Enforcing であること
sestatus

# NFS 上のデータをアプリが読み書きする場合のブール値
setsebool -P nfs_export_all_rw on          # NFS サーバー側
setsebool -P httpd_use_nfs on              # Web サーバーが NFS を使う場合

# 拒否ログの確認と、必要なモジュールの生成
ausearch -m AVC,USER_AVC -ts recent
ausearch -m AVC -ts recent | audit2allow -M local_storage
semodule -i local_storage.pp''',
           caption='リスト6-1　SELinux の確認と調整')

    b.h2('ファイアウォール（firewalld）')
    b.table(
        ['用途', '許可するサービス／ポート', '許可元'],
        [
            ['SSH 保守', 'ssh（22/tcp）', '管理ネットワークのみ'],
            ['監視', 'snmp（161/udp）、または監視エージェントの待受ポート',
             '監視サーバーのみ'],
            ['NFS クライアント',
             '（受信許可は不要。クライアント側は送信のみ）', '―'],
            ['NFS サーバー（本サーバーが提供する場合）',
             'nfs、mountd、rpc-bind', '利用クライアントのみ'],
            ['iSCSI イニシエータ', '（受信許可は不要）', '―'],
            ['アプリケーション', '業務ポート', '業務クライアント'],
        ],
        widths=[24, 46, 30], caption='表6-1　ファイアウォール許可方針')

    b.code('''# 既定ゾーンの確認
firewall-cmd --get-default-zone
firewall-cmd --list-all

# 管理ネットワークからの SSH のみ許可する例
firewall-cmd --permanent --new-zone=mgmt
firewall-cmd --permanent --zone=mgmt --add-source=192.168.10.0/24
firewall-cmd --permanent --zone=mgmt --add-service=ssh
firewall-cmd --permanent --zone=public --remove-service=ssh
firewall-cmd --reload
firewall-cmd --list-all-zones | head -40''',
           caption='リスト6-2　firewalld の設定')

    b.h2('SSH のハードニング')
    b.code('''# /etc/ssh/sshd_config.d/50-hardening.conf
cat > /etc/ssh/sshd_config.d/50-hardening.conf <<'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
LoginGraceTime 30
ClientAliveInterval 300
ClientAliveCountMax 2
AllowGroups wheel sshusers
X11Forwarding no
Banner /etc/issue.net
EOF

# 設定の構文確認 → 反映（現行セッションは切らない）
sshd -t && systemctl reload sshd

# 別ターミナルで鍵ログインできることを確認してから旧セッションを閉じる
ssh -i ~/.ssh/id_ed25519 opsadmin@appsv01.example.local''',
           caption='リスト6-3　SSH のハードニング')

    b.note('PasswordAuthentication no を反映する前に、'
           '必ず公開鍵でのログインが成功することを別セッションで確認する。'
           '確認前に現行セッションを閉じると、コンソール接続以外の'
           '復旧手段を失う。', kind='warn')

    b.h2('アカウントと sudo')
    b.code('''# 運用管理者は wheel グループ、個人アカウントで作業する（共有アカウント禁止）
useradd -m -G wheel opsadmin
mkdir -p /home/opsadmin/.ssh && chmod 700 /home/opsadmin/.ssh
cp authorized_keys /home/opsadmin/.ssh/ && chmod 600 /home/opsadmin/.ssh/authorized_keys
chown -R opsadmin:opsadmin /home/opsadmin/.ssh

# sudo のログを残す
cat > /etc/sudoers.d/10-logging <<'EOF'
Defaults log_input, log_output
Defaults iolog_dir=/var/log/sudo-io
Defaults log_year, logfile="/var/log/sudo.log"
EOF
visudo -cf /etc/sudoers.d/10-logging

# パスワードポリシー
authselect select sssd with-faillock --force
faillock --user opsadmin''',
           caption='リスト6-4　アカウントと sudo の設定')

    b.h2('監査（auditd）')
    b.code('''systemctl enable --now auditd

# ストレージ設定ファイルの変更を監査対象にする
cat > /etc/audit/rules.d/50-storage.rules <<'EOF'
-w /etc/multipath.conf -p wa -k storage_config
-w /etc/iscsi/ -p wa -k storage_config
-w /etc/nvme/ -p wa -k storage_config
-w /etc/fstab -p wa -k storage_config
-w /etc/exports -p wa -k storage_config
EOF
augenrules --load
auditctl -l

# 検索
ausearch -k storage_config -ts today''',
           caption='リスト6-5　auditd による設定変更監査')

    # ================================================== 第7章
    b.h1('ローカルストレージ構成')

    b.h2('LVM の操作')
    b.code('''# 物理ボリュームの作成と拡張
pvcreate /dev/sdb
vgextend vg_system /dev/sdb
vgs; pvs

# 論理ボリュームの拡張（XFS はオンライン拡張可・縮小不可）
lvextend -L +16G /dev/vg_system/lv_var
xfs_growfs /var
df -hT /var

# スナップショット（短時間のバックアップ整合点用）
lvcreate -s -L 8G -n lv_var_snap /dev/vg_system/lv_var
lvremove /dev/vg_system/lv_var_snap''',
           caption='リスト7-1　LVM の基本操作')

    b.note('XFS はオンライン拡張のみ可能で縮小できない。'
           '容量設計を誤った場合は、新しい論理ボリュームを作成して'
           'データを移送する必要がある。初期サイズは控えめにし、'
           '運用で拡張する方針が安全である。')

    b.h2('ファイルシステムとマウントオプション')
    b.table(
        ['対象', '推奨マウントオプション', '意図'],
        [
            ['/tmp', 'defaults,nosuid,nodev,noexec',
             '一時領域からの実行と特権昇格を防ぐ'],
            ['/var/log', 'defaults,nosuid,nodev,noexec', '同上'],
            ['/home', 'defaults,nosuid,nodev', 'デバイスファイル作成を防ぐ'],
            ['業務データ（ローカル）', 'defaults,noatime',
             'アクセス時刻の更新を止め、書き込みを削減する'],
            ['NFS（ONTAP）', '第20章を参照', '―'],
            ['LUN（iSCSI/FC）', '第21章を参照（_netdev 必須）', '―'],
        ],
        widths=[22, 36, 42], caption='表7-1　マウントオプションの推奨値')

    b.code('''# UUID でマウントする（デバイス名は起動順で変わるため）
blkid /dev/mapper/vg_system-lv_var

cat >> /etc/fstab <<'EOF'
UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  /var  xfs  defaults  0 0
EOF

# 構文確認（fstab を壊すと起動不能になるため再起動前に必ず実行）
mount -a
systemctl daemon-reload
findmnt --verify''',
           caption='リスト7-2　fstab の記述と検証')

    b.note('/etc/fstab の記述を誤ると次回起動時に'
           'emergency mode に入りサービスが起動しない。'
           '編集後は必ず「mount -a」と「findmnt --verify」を実行し、'
           'エラーが出ないことを確認してから再起動する。', kind='warn')

    b.h2('I/O スケジューラとキュー設定')
    b.code('''# 現在のスケジューラ確認
cat /sys/block/sda/queue/scheduler

# udev ルールで恒久設定（NVMe は none、SAS/SATA SSD は mq-deadline）
cat > /etc/udev/rules.d/60-ioscheduler.rules <<'EOF'
ACTION=="add|change", KERNEL=="nvme[0-9]n[0-9]", ATTR{queue/scheduler}="none"
ACTION=="add|change", KERNEL=="sd[a-z]", ATTR{queue/rotational}=="0", ATTR{queue/scheduler}="mq-deadline"
EOF
udevadm control --reload
udevadm trigger --subsystem-match=block''',
           caption='リスト7-3　I/O スケジューラの設定')

    # ================================================== 第8章
    b.h1('運用基盤の設定')

    b.h2('systemd サービス管理')
    b.code('''# 自動起動するサービスの棚卸し
systemctl list-unit-files --state=enabled --no-pager

# 不要サービスの停止（例）
systemctl disable --now cups avahi-daemon bluetooth 2>/dev/null

# 起動時間の分析
systemd-analyze blame | head -20
systemd-analyze critical-chain

# 失敗ユニットの確認（日次点検項目）
systemctl --failed''',
           caption='リスト8-1　systemd の管理')

    b.h2('ログ管理')
    b.code('''# journald の永続化とサイズ上限
mkdir -p /var/log/journal
cat > /etc/systemd/journald.conf.d/50-persist.conf <<'EOF'
[Journal]
Storage=persistent
SystemMaxUse=4G
SystemMaxFileSize=256M
MaxRetentionSec=90day
EOF
systemctl restart systemd-journald
journalctl --disk-usage

# rsyslog でログサーバーへ転送（TCP）
cat > /etc/rsyslog.d/90-forward.conf <<'EOF'
*.* action(type="omfwd" target="syslog.example.local" port="514" protocol="tcp"
           queue.type="LinkedList" queue.filename="fwdRule1"
           action.resumeRetryCount="-1" queue.saveOnShutdown="on")
EOF
systemctl restart rsyslog''',
           caption='リスト8-2　ログの永続化と集約')

    b.para('ONTAP 側の EMS ログも同じ syslog サーバーへ集約すると、'
           'ホストとストレージのイベントを時系列で突き合わせられる。'
           'ONTAP 側の設定は第26章で述べる。')

    b.h2('バックアップ方針')
    b.table(
        ['対象', '方式', '頻度', '保存世代'],
        [
            ['OS 領域（/、/etc）', '構成管理ツールで再現可能にする＋'
                                   '/etc の tar アーカイブ',
             '変更時＋週次', '4 世代'],
            ['業務データ（ONTAP 上）', 'ONTAP Snapshot ＋ SnapMirror/SnapVault',
             '第27章参照', '第27章参照'],
            ['データベース', 'DB 固有のバックアップ（RMAN、pg_basebackup 等）'
                             '＋整合点 Snapshot',
             '日次', '14 世代'],
            ['構成情報', 'sosreport、nmcli export、multipath -ll の出力',
             '構成変更時', '全世代保管'],
        ],
        widths=[20, 42, 16, 22], caption='表8-1　バックアップ方針')

    b.code('''# 構成情報の採取（障害時にサポートへ提出する一式）
sosreport --batch --case-id=<案件番号>

# 個別採取（日常の構成記録用）
mkdir -p /var/backup/config/$(date +%Y%m%d)
cd /var/backup/config/$(date +%Y%m%d)
tar czf etc.tar.gz /etc
lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,UUID > lsblk.txt
multipath -ll > multipath.txt 2>/dev/null
nmcli connection show > nmcli.txt
rpm -qa | sort > rpm.txt''',
           caption='リスト8-3　構成情報の採取')

    b.h2('監視エージェント')
    b.bullets([
        'OS のリソース監視（CPU、メモリ、ディスク使用率、ロードアベレージ）',
        'ファイルシステム使用率のしきい値監視（警告 80%、危険 90% が一般的）',
        'systemctl --failed の検知',
        'マルチパスのパス数監視（multipath -ll のパス数が設計値を下回ったら警報）',
        'NFS マウントの生存監視（stat コマンドのタイムアウト検知）',
        'ログの特定パターン監視（I/O error、multipath failed path、nfs: server not responding）',
    ])

    b.note('マルチパスのパス数監視は、片系パス障害を'
           '見逃さないために必須である。'
           '両系が落ちるまで業務影響が出ないため、'
           '監視していないと片系障害に気づかないまま'
           '残る 1 本が落ちて全断する事故につながる。')

    # ================================================== 第9章
    b.h1('Linux サーバー構築チェックリスト')

    b.para('構築完了判定は、次のチェックリストをすべて「OK」にすることで行う。'
           '各項目はエビデンス（コマンド出力）を取得して保管する。')

    b.table(
        ['No', '確認項目', '確認コマンド／方法', '合格基準'],
        [
            ['1', 'OS 版数', 'cat /etc/os-release', '設計値と一致'],
            ['2', 'カーネル版数', 'uname -r', 'IMT 掲載版数と一致'],
            ['3', 'パッチ適用状況', 'dnf check-update', '未適用の重要更新なし'],
            ['4', 'パーティション構成', 'lsblk / df -hT', '設計値と一致'],
            ['5', 'LVM 構成', 'vgs / lvs', '設計値と一致'],
            ['6', 'マウントオプション', 'findmnt', '表7-1 に準拠'],
            ['7', 'fstab の妥当性', 'findmnt --verify', 'エラーなし'],
            ['8', 'ホスト名', 'hostnamectl', '設計値と一致'],
            ['9', 'IP アドレス', 'ip -br addr', '設計値と一致'],
            ['10', 'ボンディング状態', 'cat /proc/net/bonding/bond0',
             'スレーブ 2 本とも up'],
            ['11', 'MTU', 'ip link show / ping -M do -s 8972',
             '設計値、疎通 OK'],
            ['12', '名前解決', 'dig 正引き・逆引き', '正逆とも解決'],
            ['13', 'デフォルトゲートウェイ', 'ip route', '設計値と一致'],
            ['14', '時刻同期', 'chronyc sources / tracking',
             '^* で同期、オフセット 100ms 未満'],
            ['15', 'タイムゾーン', 'timedatectl', 'Asia/Tokyo'],
            ['16', 'SELinux', 'getenforce', 'Enforcing'],
            ['17', 'ファイアウォール', 'firewall-cmd --list-all-zones',
             '設計どおりの許可のみ'],
            ['18', 'SSH 設定', 'sshd -T | grep -E "permitrootlogin|passwordauth"',
             'no / no'],
            ['19', 'sudo 設定', 'visudo -c', 'エラーなし'],
            ['20', 'auditd', 'systemctl is-active auditd / auditctl -l',
             'active、ルート適用済'],
            ['21', 'kdump', 'systemctl is-active kdump / kdumpctl status',
             'active'],
            ['22', 'ログ永続化', 'journalctl --disk-usage',
             '/var/log/journal に出力'],
            ['23', 'ログ転送', 'syslog サーバー側で受信確認', '受信あり'],
            ['24', '失敗ユニット', 'systemctl --failed', '0 件'],
            ['25', '起動時エラー', 'journalctl -p err -b', '未解決の err なし'],
            ['26', 'ストレージ関連\nパッケージ',
             'rpm -q nfs-utils iscsi-initiator-utils device-mapper-multipath nvme-cli',
             'すべて導入済'],
            ['27', 'tuned プロファイル', 'tuned-adm active', '設計値と一致'],
            ['28', '構成情報採取', 'sosreport の生成', 'ファイル取得済'],
        ],
        widths=[5, 22, 43, 30], caption='表9-1　Linux サーバー構築チェックリスト',
        align_center_cols=[0])

    b.note('チェックリストは「実施した」ではなく'
           '「出力を確認した」ことをもって合格とする。'
           'コマンド出力をテキストで保存し、'
           '構築完了報告書に添付すること。'
           '運用移行後の障害調査で、構築時点の正常値との'
           '比較が唯一の手がかりになる場面が多い。')
