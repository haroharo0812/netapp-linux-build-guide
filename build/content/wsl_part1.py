# -*- coding: utf-8 -*-
"""WSL 学習環境ガイド 第1章〜第7章"""


def build(b):
    # ================================================== 第1章
    b.h1('本書の目的と学習ゴール')

    b.h2('本書の位置付け')
    b.para('本書は、Windows 11 の WSL（Windows Subsystem for Linux）を'
           '学習環境として構築し、その上で NetApp ONTAP に関する知識と'
           '操作技能を習得するための手引きである。'
           '別冊の『Linux サーバー／NetApp ONTAP 構築・設定・運用手順書』'
           '（文書番号 NA-LNX-2026-001。以下「本番手順書」）で扱う'
           '本番環境の作業を、個人の Windows 端末上で'
           '可能な範囲まで事前に練習することを目的とする。')

    b.h2('本書が正直に述べること')
    b.para('WSL 上に NetApp ONTAP そのものを構築することは、'
           '一般的な Windows 端末では実現できない。'
           'また、WSL で何ができるかは WSL のバージョンと'
           'Linux カーネルの構成に強く依存する。'
           'この点を曖昧にしたまま手順を並べても学習にならないため、'
           '本書では最初に可否を明示し、そのうえで'
           '「WSL で何が学べて、何が学べないか」を切り分ける。')

    b.note('本書 v1.0 は WSL 2.4.11.0（カーネル 5.15.167.4）での実測に'
           '基づいており、iSCSI・NVMe-oF・マルチパスは'
           '「標準カーネルでは不可」と記載していた。'
           'その後の WSL 更新（2.7.14.0 / カーネル 6.18.33.2）で'
           'これらがすべて利用可能になったため、v1.1 で全面的に'
           '実測を取り直した。判定はカーネル版数で変わるので、'
           '演習の前に必ず第3章の手順で自分の環境を確認すること。',
           kind='warn')

    b.table(
        ['やりたいこと', '本端末の WSL での可否', '本書での扱い'],
        [
            ['WSL を Linux サーバーの学習環境にする', '可能',
             '第4章〜第7章'],
            ['WSL を NFS クライアントにして\nONTAP のボリュームをマウントする',
             '可能（NFSv3 / v4.1 / v4.2 すべて対応）',
             '第9章'],
            ['WSL 内に NFS サーバーを立てて\nマウント演習をする',
             '可能（カーネル NFS サーバーを搭載）',
             '第10章'],
            ['WSL を ONTAP の管理・自動化ホストにする\n'
             '（REST API / Python / Ansible / Harvest）',
             '可能。ONTAP 実機または評価環境への\nネットワーク到達性が必要',
             '第11章'],
            ['WSL を iSCSI イニシエータにする',
             '可能（カーネル 6.18 系。5.15 系では不可）',
             '第12章'],
            ['WSL を NVMe/TCP ホストにする',
             '可能（カーネル 6.18 系。5.15 系では不可）',
             '第12章'],
            ['WSL 上でマルチパス（dm-multipath）を扱う',
             '可能（カーネル 6.18 系。5.15 系では不可）',
             '第12章'],
            ['WSL 内に iSCSI ターゲットを立てて\nイニシエータから接続する',
             '可能（LIO ターゲットもカーネルに含まれる）',
             '第12章'],
            ['ONTAP Simulator を WSL 上で動かす',
             '不可。VMware Workstation 等の\nハイパーバイザーが別途必要',
             '第13章'],
            ['ONTAP Select を WSL 上で動かす',
             '不可。本端末はハードウェア要件を満たさない',
             '第13章'],
        ],
        widths=[28, 40, 32], caption='表1-1　WSL でできること・できないこと')

    b.h2('学習ゴール')
    b.numbers([
        'WSL2 の仕組みを理解し、自力で導入・設定・バックアップができる。',
        'Linux サーバーの基本操作（パッケージ管理、systemd、'
        'ネットワーク、ユーザー、ログ）を WSL 上で反復練習できる。',
        'NFS のマウント・エクスポート・権限設計を、'
        '実際に手を動かして理解する。',
        'ONTAP の REST API と Python クライアントライブラリを使い、'
        '構成情報の取得や容量レポートの作成ができる。',
        'カーネル構成（kernel config）がストレージプロトコルの'
        '可否をどう決めるかを、実物を見て理解する。'
        'また、その判定が WSL の更新で変わることを理解する。',
        'iSCSI ターゲットとイニシエータを WSL 内に立て、'
        'ログイン・デバイス認識・マルチパスの挙動を'
        '自分の手で確かめる。',
        'ONTAP の検証環境（Simulator / Select）を動かすために'
        '何が必要か、要件を自分で判断できる。',
    ])

    b.h2('本書の前提')
    b.bullets([
        'Windows 11（本書の検証環境は 10.0.26300）',
        'ローカル管理者権限があること（WSL の導入・更新に必要）',
        'インターネット接続があること（パッケージ取得に必要）',
        '仮想化支援機能（Intel VT-x / AMD-V）が BIOS で有効であること',
    ])

    # ================================================== 第2章
    b.h1('WSL の基礎知識')

    b.h2('WSL1 と WSL2 の違い')
    b.table(
        ['項目', 'WSL1', 'WSL2'],
        [
            ['アーキテクチャ',
             'Linux システムコールを Windows カーネルが'
             '変換して実行する翻訳レイヤー',
             'Hyper-V 上の軽量 VM で実際の Linux カーネルが動作する'],
            ['Linux カーネル', 'なし（エミュレーション）',
             'あり（Microsoft がビルドした本物のカーネル）'],
            ['システムコール互換性', '限定的。動かないソフトがある', '完全'],
            ['/mnt/c の性能', '高速', '相対的に低速（9p / virtiofs 経由）'],
            ['Linux ファイルシステム内の性能', '低速', '高速（ext4 on VHDX）'],
            ['Docker', '使えない', '使える'],
            ['カーネルモジュール', '使えない',
             '使える（カーネル 6.18 系では 961 個）'],
            ['本書の対象', '対象外', '対象'],
        ],
        widths=[20, 38, 42], caption='表2-1　WSL1 と WSL2 の比較')

    b.h2('WSL2 のアーキテクチャ')
    b.para('WSL2 の重要な特性を挙げる。'
           'これらは後の章で「なぜその制約があるのか」を'
           '理解する土台になる。')
    b.bullets([
        'WSL2 は Hyper-V のユーティリティ VM 上で動作する。'
        'Windows のタスクマネージャーからは Vmmem / vmmemWSL として見える。',
        'インストールした複数のディストリビューションは、'
        '同一の VM 上で同一のカーネルを共有する。'
        'ディストリごとに別カーネルにはできない。',
        'カーネルは Microsoft が WSL2-Linux-Kernel リポジトリで'
        '公開している構成でビルドされている。'
        '一般のディストリビューションのカーネルとは構成が異なる。',
        'ネットワークは既定で NAT モード。'
        'すべてのディストリビューションが同じ IP アドレスを共有する。',
        'ファイルシステムは ext4 の仮想ディスク（VHDX）。'
        'Windows 側のドライブは /mnt/c として 9p または virtiofs で'
        'マウントされる。',
        'init プロセスは既定では WSL 独自の init であり、'
        'systemd は wsl.conf で明示的に有効化する必要がある。',
    ])

    b.h2('用語')
    b.table(
        ['用語', '意味'],
        [
            ['ディストリビューション', 'WSL にインストールした Linux 環境。'
                                       '1 つの VHDX ファイルに対応する'],
            ['.wslconfig',
             'Windows ユーザープロファイル直下に置く、'
             'WSL2 の VM 全体に対する設定ファイル'],
            ['wsl.conf',
             '各ディストリビューションの /etc/wsl.conf に置く、'
             'そのディストリビューション固有の設定ファイル'],
            ['WSLg', 'Linux の GUI アプリケーションを'
                     'Windows 上に表示する仕組み'],
            ['virtiofs',
             '新しい WSL で採用された Windows ドライブ共有方式。'
             '従来の 9p より高速'],
            ['ミラーモード\n（mirrored）',
             'Windows のネットワークインターフェイスを'
             'そのまま Linux 側にも見せるネットワークモード'],
        ],
        widths=[22, 78], caption='表2-2　WSL 関連用語')

    # ================================================== 第3章
    b.h1('本端末の実測環境')

    b.para('本章の内容は、2026年9月22日に本端末上で'
           '実際にコマンドを実行して得た結果である。'
           '以降の章の判断はすべてこの実測値に基づく。')

    b.note('本章の値は同日中に 2 回測定している。'
           '1 回目（午前）は WSL 2.4.11.0 / カーネル 5.15.167.4、'
           '2 回目（午後）は WSL を更新した後の '
           'WSL 2.7.14.0 / カーネル 6.18.33.2 である。'
           '本章の表はすべて 2 回目の値であり、'
           '差分は 3.6 節にまとめた。')

    b.h2('ハードウェアと Windows')
    b.table(
        ['項目', '実測値', '評価'],
        [
            ['CPU', 'Intel N95（4 コア / 4 スレッド）',
             '仮想化支援（vmx）は有効。'
             'コア数は ONTAP Select の要件（6 コア以上）に届かない'],
            ['メモリ', '15.8 GB',
             'WSL2 の既定割当は物理の 50%（約 7.9GB）。'
             'ONTAP Simulator の単体要件（6GB）は満たすが、'
             '2 ノード構成（12GB）は厳しい'],
            ['ストレージ空き容量', 'C ドライブ 約 111 GB',
             'ONTAP Simulator 1 台分（40GB）は確保できる'],
            ['Windows', 'Windows 11 Pro 10.0.26300',
             'WSL2 のすべての機能が利用可能'],
            ['ハイパーバイザー', '動作中（HypervisorPresent = True）',
             'Hyper-V 有効。VMware Workstation を併用する場合は'
             'WHP（Windows Hypervisor Platform）経由となり性能が落ちる'],
        ],
        widths=[16, 30, 54], caption='表3-1　本端末のハードウェア実測値')

    b.h2('WSL の状態')
    b.table(
        ['項目', '実測値', '備考'],
        [
            ['WSL バージョン', '2.7.14.0',
             '2026年9月11日リリースの安定版'],
            ['カーネル', '6.18.33.2-microsoft-standard-WSL2',
             'ストレージ関連の構成が 5.15 系から大きく変わっている'
             '（表3-4）'],
            ['WSLg', '1.0.73.2', '―'],
            ['既定ディストリビューション', 'OracleLinux_9_1', 'WSL2'],
            ['インストール済み\nディストリビューション',
             'OracleLinux_9_1（既定）\nAlmaLinux-9\ndocker-desktop\nNetAppLab（学習用）',
             'いずれも WSL2。NetAppLab は第6章の手順で作成した'
             '使い捨ての学習環境'],
            ['ネットワークモード', 'NAT', 'wslinfo --networking-mode の出力'],
            ['IP アドレス', '192.168.45.119/20（eth0）',
             'Windows 側からは localhost 経由でアクセスできる'],
            ['.wslconfig', '[wsl2] debugConsole=true のみ',
             'メモリ・CPU の明示的な割当はされていない。'
             '既定で物理の 50%（約 7.6GiB）が割り当たっている'],
            ['Windows ドライブ共有', '9p（/mnt/c）',
             '2.7.14 でも本端末では 9p のまま。'
             'wsl.conf で metadata オプションを付けている'],
        ],
        widths=[20, 34, 46], caption='表3-2　本端末の WSL 実測値')

    b.h2('学習用ディストリビューション NetAppLab の状態')
    b.para('第6章の手順で作成した学習用サンドボックス '
           'NetAppLab の状態を示す。'
           'ベースは OracleLinux_9_1 であり、'
           'インポート後に wsl.conf で systemd を有効化している。')
    b.table(
        ['項目', '実測値', '備考'],
        [
            ['OS', 'Oracle Linux Server 9.1（ID_LIKE=fedora）',
             'リポジトリは el9_8 のパッケージを提供している'],
            ['PID 1', 'systemd',
             '/etc/wsl.conf の [boot] systemd=true による'],
            ['既定ユーザー', 'admin（uid 1000、wheel 所属）',
             'wsl.conf の [user] default で指定。'
             'インポート直後は root になるため明示が必要'],
            ['cgroup', 'cgroup2fs',
             'systemd 有効時は統合階層になる'],
            ['/dev/kvm', '存在する（crw-rw---- root 991 10, 232）',
             '入れ子の仮想化が利用可能'],
            ['ロード可能な\nカーネルモジュール', '961 個',
             'ストレージ系（iSCSI、NVMe-oF、dm-multipath、'
             'SCSI デバイスハンドラ、LIO ターゲット）を含む'],
            ['modprobe', '/usr/sbin/modprobe', '利用可能'],
            ['systemctl is-system-running', 'degraded',
             'getty@tty1 と user@1000 が failed になるが、'
             'WSL では tty が無いため正常。演習に支障はない'],
        ],
        widths=[18, 36, 46], caption='表3-3　NetAppLab の状態')

    b.note('systemd を有効にした WSL では '
           '「systemctl is-system-running」が degraded を返すのが通常である。'
           'getty@tty1.service は物理コンソールが無いため、'
           'user@1000.service は WSL のログインセッションの作り方の違いにより'
           '失敗する。running を期待して調査を始めないこと。')

    b.h2('カーネル構成の実測（最重要）')
    b.para('本端末の WSL2 カーネルの構成は /proc/config.gz から'
           '直接読み出せる。ストレージ関連の'
           '主要オプションの実測結果を次に示す。'
           'この表が、本書で「何ができて何ができないか」を'
           '決定づけている。')

    b.code('''# 実行したコマンド
zcat /proc/config.gz | grep -E "^CONFIG_(ISCSI|NVME|DM_MULTIPATH|NFS|CIFS|KVM|XFS)"''',
           caption='リスト3-1　カーネル構成の確認方法')

    b.table(
        ['カーネルオプション', '実測値', '意味'],
        [
            ['CONFIG_NFS_FS', 'm', 'NFS クライアントが使える'],
            ['CONFIG_NFS_V4', 'm', 'NFSv4 クライアントが使える'],
            ['CONFIG_NFS_V4_1', 'y', 'NFSv4.1 が使える'],
            ['CONFIG_NFS_V4_2', 'y', 'NFSv4.2 が使える（5.15 系では不可）'],
            ['CONFIG_NFSD', 'm', 'カーネル NFS サーバーが使える'],
            ['CONFIG_NFSD_PNFS', 'y', 'pNFS サーバー機能あり'],
            ['CONFIG_SUNRPC_GSS', 'm', 'Kerberos NFS（krb5）が使える'],
            ['CONFIG_CIFS', 'm', 'SMB クライアントが使える'],
            ['CONFIG_XFS_FS', 'y', 'XFS が使える'],
            ['CONFIG_SCSI', 'y', 'SCSI サブシステムがある'],
            ['CONFIG_SCSI_ISCSI_ATTRS', 'y',
             'iSCSI トランスポート属性あり'],
            ['CONFIG_ISCSI_TCP', 'm',
             '→ iscsiadm で実際に接続でき、\n/dev/sd* が生成される'],
            ['CONFIG_ISCSI_BOOT_SYSFS', 'm', 'iSCSI ブート情報の sysfs'],
            ['CONFIG_NVME_CORE', 'y', 'NVMe コアあり'],
            ['CONFIG_BLK_DEV_NVME', 'y', 'NVMe ブロックデバイス対応'],
            ['CONFIG_NVME_FABRICS', 'm', 'NVMe over Fabrics 対応'],
            ['CONFIG_NVME_TCP', 'm', '→ NVMe/TCP が使える'],
            ['CONFIG_NVME_MULTIPATH', 'y',
             'ネイティブ NVMe マルチパスが使える'],
            ['CONFIG_BLK_DEV_DM', 'y', 'device-mapper あり'],
            ['CONFIG_DM_MULTIPATH', 'm',
             '→ dm-multipath が使える'],
            ['CONFIG_SCSI_DH / _ALUA', 'y / m',
             'SCSI デバイスハンドラ（ALUA）あり'],
            ['CONFIG_TARGET_CORE', 'm', 'LIO ターゲット基盤あり'],
            ['CONFIG_ISCSI_TARGET', 'm',
             '→ WSL 内に iSCSI ターゲットを立てられる'],
            ['CONFIG_NVME_TARGET', 'm', 'NVMe-oF ターゲットも立てられる'],
            ['CONFIG_DM_CRYPT', 'm', 'ディスク暗号化が使える'],
            ['CONFIG_MD', 'y', 'ソフトウェア RAID / LVM の基盤'],
            ['CONFIG_KVM / KVM_INTEL', 'm / m', '入れ子の仮想化が使える'],
            ['CONFIG_VHOST_NET', 'm', 'KVM ゲストの高速ネットワーク'],
            ['CONFIG_VFIO', 'm', 'デバイスパススルーの基盤あり'],
        ],
        widths=[28, 14, 58],
        caption='表3-4　本端末の WSL2 カーネル構成（カーネル 6.18.33.2 実測）')

    b.note('この表が示す結論は v1.0 から反転している。'
           'カーネル 6.18 系の WSL2 は、ファイル共有（NFS / SMB）に加えて'
           'ブロックストレージのネットワーク接続'
           '（iSCSI / NVMe-oF）とマルチパスをすべてサポートする。'
           'さらに LIO ターゲットも含まれるため、'
           'WSL 内だけでターゲットとイニシエータの両方を立てて'
           '演習できる。カスタムカーネルのビルドはもはや不要である。')

    b.code('''# モジュールが実際に読み込めることの確認（root で実行）
sudo modprobe iscsi_tcp
sudo modprobe nvme_tcp
sudo modprobe dm_multipath
sudo modprobe scsi_dh_alua

lsmod | grep -E "iscsi|nvme|multipath|scsi_dh"

# 実行結果（本端末）
# scsi_dh_alua           20480  0
# dm_multipath           36864  0
# nvme_tcp               73728  0
# nvme_fabrics           32768  1 nvme_tcp
# iscsi_tcp              20480  0
# libiscsi_tcp           28672  1 iscsi_tcp
# libiscsi               65536  2 libiscsi_tcp,iscsi_tcp''',
           caption='リスト3-2　ストレージ系モジュールのロード確認')

    b.h2('パッケージの入手可否')
    b.para('Oracle Linux 9.1 のリポジトリから、'
           'ストレージ関連パッケージがすべて取得可能であることを確認した。')
    b.table(
        ['パッケージ', 'リポジトリ上の版数', 'WSL での有用性'],
        [
            ['nfs-utils', '2.5.4-42.0.1.el9_8', '有用（カーネル対応あり）'],
            ['cifs-utils', '7.6-2.el9_8', '有用（カーネル対応あり）'],
            ['autofs', '5.1.7-65.0.1.el9_8.3', '有用'],
            ['iscsi-initiator-utils', '6.2.1.11-1.git4b3e853.0.1.el9_8.2',
             '有用（カーネル 6.18 系なら実接続可）'],
            ['nvme-cli', '2.16-1.0.1.el9',
             '有用（カーネル 6.18 系なら実接続可）'],
            ['device-mapper-multipath', '0.8.7-45.el9',
             '有用（カーネル 6.18 系ならパス集約可）'],
            ['targetcli', '2.1.57-3.0.1.el9（ol9_appstream）',
             '有用。WSL 内に iSCSI ターゲットを立てられる'],
            ['sg3_utils', '1.47-10.el9_8.1', '有用'],
            ['ansible-core', '2.14.18-3.el9_8.1', '有用（ONTAP 自動化に使える）'],
        ],
        widths=[26, 32, 42], caption='表3-5　パッケージ入手可否の実測')

    b.h2('WSL 更新による判定の変化')
    b.para('本端末では、同じ日のうちに WSL の更新が入り、'
           'ストレージ関連の可否が反転した。'
           '学習環境を作るときに最初に確認すべき点として、'
           '差分を残しておく。')

    b.table(
        ['項目', '更新前（午前）', '更新後（午後）'],
        [
            ['WSL バージョン', '2.4.11.0', '2.7.14.0'],
            ['カーネル', '5.15.167.4', '6.18.33.2'],
            ['WSLg', '1.0.65', '1.0.73.2'],
            ['ロード可能モジュール数', '14', '961'],
            ['iSCSI イニシエータ', '不可（CONFIG_ISCSI_TCP 未設定）',
             '可（=m）'],
            ['NVMe over Fabrics', '不可（CONFIG_NVME_TCP 未設定）', '可（=m）'],
            ['dm-multipath', '不可（未設定）', '可（=m）'],
            ['SCSI デバイスハンドラ', '不可（未設定）', '可（=y / ALUA=m）'],
            ['LIO ターゲット', '不可', '可（TARGET_CORE / ISCSI_TARGET / '
                                       'NVME_TARGET すべて =m）'],
            ['NFSv4.2', '不可（未設定）', '可（=y）'],
            ['NFS / SMB クライアント', '可（組み込み）', '可（モジュール）'],
            ['KVM', '可（組み込み）', '可（モジュール）'],
        ],
        widths=[22, 38, 40],
        caption='表3-6　WSL 更新前後の差分（同一端末・同日実測）')

    b.note('この事実から学ぶべきことは 2 つある。'
           '1 つは、WSL でできることは固定ではなく'
           'WSL 本体の更新で変わるということ。'
           'もう 1 つは、書かれた情報を鵜呑みにせず'
           '「自分の環境で /proc/config.gz を読む」習慣が'
           '判断の基礎になるということである。'
           '本書の記述も、読む時点では古くなっている可能性がある。')

    b.code('''# 自分の環境の判定（演習を始める前に必ず実行する）
wsl.exe --version
uname -r
zcat /proc/config.gz | grep -E "^CONFIG_(ISCSI_TCP|NVME_TCP|DM_MULTIPATH|NFS_V4_2)="

# 何も表示されなければ 5.15 系の可能性が高い。次で更新する
#   PowerShell(管理者): wsl --update
#   その後             : wsl --shutdown''',
           caption='リスト3-3　自分の環境がどちらかを判定する')

    # ================================================== 第4章
    b.h1('WSL の導入手順')

    b.para('本端末には既に WSL2 が導入済みであるが、'
           '新しい端末で同じ環境を再現するための手順を記す。'
           '既存環境の更新手順も併記する。')

    b.h2('事前確認')
    b.code('''# PowerShell（管理者）で実行
# Windows のバージョン確認（WSL2 は Windows 10 2004 以降 / Windows 11）
winver

# 仮想化が有効か確認（「仮想化: 有効」であること）
systeminfo | Select-String "Hyper-V", "仮想化"

# 既存の WSL の状態
wsl --status
wsl --version
wsl -l -v''',
           caption='リスト4-1　事前確認')

    b.h2('新規導入')
    b.code('''# PowerShell（管理者）
# 既定（Ubuntu）を含めて一括導入
wsl --install

# ディストリビューションを選んで導入する場合
wsl --list --online
wsl --install -d OracleLinux_9_1
wsl --install -d AlmaLinux-9

# ディストリビューションを入れず WSL の基盤だけ導入する
wsl --install --no-distribution

# 再起動後、初回起動でユーザー名とパスワードを設定する
wsl -d OracleLinux_9_1''',
           caption='リスト4-2　WSL の新規導入')

    b.note('本番手順書で扱う RHEL 系の練習には、'
           'Oracle Linux 9 / AlmaLinux 9 / Rocky Linux 9 のいずれかが'
           '適している。dnf、firewalld、SELinux、systemd の'
           '作法が RHEL と同じであるためである。'
           'ただし WSL では SELinux と firewalld は'
           '実質的に機能しない（第7章参照）。')

    b.h2('WSL 本体の更新')
    b.code('''# 現在のバージョン確認
wsl --version

# 更新
wsl --update

# 事前リリース版を使う場合（本番端末では非推奨）
wsl --update --pre-release

# 更新後は必ず再起動して反映する
wsl --shutdown
wsl --version''',
           caption='リスト4-3　WSL の更新')

    b.table(
        ['バージョン', 'リリース日', '位置付け'],
        [
            ['2.7.14', '2026年9月11日', '安定版'],
            ['2.9.12', '2026年9月14日', '事前リリース版'],
            ['2.4.11.0', '―', '本端末の更新前の状態（カーネル 5.15 系）'],
        ],
        widths=[22, 24, 54], caption='表4-1　WSL のバージョン（2026年9月時点）',
        align_center_cols=[0, 1])

    b.note('WSL の更新はストレージ学習の前提を変える。'
           '本端末では 2.4.11.0（カーネル 5.15.167.4）から'
           '2.7.14.0（カーネル 6.18.33.2）へ更新したことで、'
           'iSCSI・NVMe-oF・マルチパスが'
           '「不可」から「可」に変わった（表3-6）。'
           'ストレージの演習をするなら、まず wsl --update を実行する。'
           '更新前にディストリビューションのエクスポート'
           '（第6章）を取得しておくこと。', kind='warn')

    # ================================================== 第5章
    b.h1('WSL の構成設定')

    b.h2('設定ファイルの使い分け')
    b.table(
        ['ファイル', '配置場所', '適用範囲', '反映方法'],
        [
            ['.wslconfig', 'C:\\Users\\<ユーザー名>\\.wslconfig',
             'WSL2 の VM 全体（全ディストリビューション共通）',
             'wsl --shutdown 後に再起動'],
            ['wsl.conf', '各ディストリビューションの /etc/wsl.conf',
             'そのディストリビューションのみ',
             'そのディストリビューションの再起動'],
        ],
        widths=[12, 30, 34, 24], caption='表5-1　設定ファイルの使い分け')

    b.h2('.wslconfig の主な設定')
    b.table(
        ['設定', '既定値', '説明'],
        [
            ['memory', '物理メモリの 50%',
             'VM に割り当てるメモリ。本端末では約 7.9GB'],
            ['processors', 'Windows と同数', '割り当てる論理プロセッサ数'],
            ['kernel', 'Microsoft 製カーネル',
             'カスタムカーネルへの絶対パス（Windows パス）'],
            ['kernelModules', '―',
             'カーネルモジュールを収めた VHD へのパス。'
             'マウントできるのは 1 つの VHDX のみ'],
            ['networkingMode', 'nat',
             'nat / mirrored / none / consomme'],
            ['dnsTunneling', 'true', 'DNS 要求の中継方式を変更する'],
            ['firewall', 'true', 'Windows のファイアウォール規則を'
                                  'WSL のトラフィックにも適用する'],
            ['autoProxy', 'true', 'Windows の HTTP プロキシ設定を引き継ぐ'],
            ['nestedVirtualization', 'true',
             '入れ子の仮想化（Windows 11 以降）'],
            ['vmIdleTimeout', '60000 ms',
             'アイドル後に VM を停止するまでの時間'],
            ['safeMode', 'false', '復旧モード'],
            ['sparseVhd（experimental）', 'false',
             '新規 VHD をスパース形式にし、'
             '削除したデータ分のディスクを解放しやすくする'],
            ['autoMemoryReclaim（experimental）', 'dropCache',
             'disabled / gradual / dropCache'],
        ],
        widths=[22, 20, 58], caption='表5-2　.wslconfig の主な設定')

    b.code('''# C:\\Users\\<ユーザー名>\\.wslconfig の記述例
[wsl2]
memory=8GB
processors=4
networkingMode=mirrored
dnsTunneling=true
firewall=true
autoProxy=true
nestedVirtualization=true
vmIdleTimeout=-1
debugConsole=false

# カスタムカーネルを使う場合（第12章）
# kernel=C:\\\\Users\\\\HideoA\\\\wsl\\\\bzImage
# kernelModules=C:\\\\Users\\\\HideoA\\\\wsl\\\\modules.vhdx

[experimental]
sparseVhd=true
autoMemoryReclaim=gradual''',
           caption='リスト5-1　.wslconfig の記述例')

    b.note('.wslconfig のパス指定では、バックスラッシュを'
           '2 つ重ねて書く（C:\\\\Users\\\\... の形式）。'
           '1 つだけだとエスケープ扱いになり設定が無効になる。')

    b.h2('ネットワークモード')
    b.table(
        ['モード', '動作', '利点', '欠点'],
        [
            ['nat（既定）',
             'WSL 用の仮想 NIC を作り NAT で外部と通信する',
             '安定。既定で動く',
             'Windows 側から WSL の待受ポートへ直接アクセスしづらい。'
             'WSL の IP が起動ごとに変わる'],
            ['mirrored',
             'Windows のネットワークインターフェイスを'
             'そのまま Linux 側にも見せる',
             'Windows と同じ IP を使える。'
             'LAN 上の他機から WSL のサービスへ到達できる。'
             'IPv6 が使える',
             'Windows 11 22H2 以降が必要。'
             '一部の VPN やセキュリティ製品と相性問題がある'],
            ['none', 'ネットワークを構成しない', '―', '通信できない'],
        ],
        widths=[12, 28, 28, 32], caption='表5-3　ネットワークモード')

    b.note('本書の第10章（WSL 内に NFS サーバーを立てる演習）では、'
           'NAT モードのままでも同一 VM 内のディストリビューション間で'
           'localhost 経由の通信ができるため支障はない。'
           'LAN 上の別マシンから WSL の NFS サーバーへ'
           'アクセスさせたい場合は mirrored モードが必要になる。')

    b.h2('wsl.conf の主な設定')
    b.table(
        ['セクション', '設定', '既定値', '説明'],
        [
            ['boot', 'systemd', 'false', 'systemd を init として使う'],
            ['boot', 'command', '―', '起動時に root で実行するコマンド'],
            ['boot', 'initTimeout', '10000 ms', 'init の起動待ち時間'],
            ['automount', 'enabled', 'true', 'Windows ドライブを自動マウント'],
            ['automount', 'root', '/mnt/', 'マウント先のルート'],
            ['automount', 'options', '―',
             'マウントオプション（metadata、uid、gid など）'],
            ['automount', 'mountFsTab', 'true', '/etc/fstab を処理する'],
            ['network', 'generateHosts', 'true', '/etc/hosts を自動生成'],
            ['network', 'generateResolvConf', 'true',
             '/etc/resolv.conf を自動生成'],
            ['network', 'hostname', 'Windows のホスト名', 'ホスト名を指定'],
            ['interop', 'enabled', 'true', 'Windows 実行ファイルを起動できる'],
            ['interop', 'appendWindowsPath', 'true',
             'Windows の PATH を引き継ぐ'],
            ['user', 'default', '―', '既定のログインユーザー'],
        ],
        widths=[12, 20, 18, 50], caption='表5-4　wsl.conf の主な設定')

    b.h2('systemd の有効化')
    b.para('WSL の既定では systemd は無効である。'
           '本番手順書の systemctl 操作を練習するには'
           'systemd を有効にする必要がある。'
           '本端末の学習用 NetAppLab では第6章の作成時に'
           '有効化済みである。')
    b.code('''# WSL 内で実行（root 権限）
sudo tee /etc/wsl.conf > /dev/null <<'EOF'
[boot]
systemd=true

[network]
generateResolvConf=true
generateHosts=true

[interop]
enabled=true
appendWindowsPath=false

[automount]
enabled=true
options="metadata,umask=22,fmask=11"
EOF

exit''',
           caption='リスト5-2　wsl.conf の設定')

    b.code('''# PowerShell 側で該当ディストリビューションを停止・再起動
wsl --terminate OracleLinux_9_1
wsl -d OracleLinux_9_1

# 確認（systemd であること）
ps -p 1 -o comm=
systemctl is-system-running
systemctl list-units --type=service --state=running''',
           caption='リスト5-3　systemd の有効化確認')

    b.note('appendWindowsPath=false にすると、'
           'WSL 内から Windows のコマンド（docker.exe など）が'
           'PATH で見つからなくなる。'
           'Docker Desktop の WSL 統合を使っている場合は'
           'true のままにするか、必要なパスだけ手動で追加する。'
           '本端末では docker が /mnt/c 配下の'
           'Docker Desktop 実行ファイルとして見えている。')

    b.h2('メモリと CPU の割当')
    b.para('本端末は物理 15.8GB・4 コアであり、'
           'WSL の既定割当は約 7.9GB・4 コアである。'
           'Windows 側の作業に支障が出る場合は明示的に制限する。')
    b.code('''# .wslconfig
[wsl2]
memory=6GB
processors=3

# 反映
wsl --shutdown

# 確認
wsl -d OracleLinux_9_1 -- free -h
wsl -d OracleLinux_9_1 -- nproc''',
           caption='リスト5-4　メモリと CPU の制限')

    # ================================================== 第6章
    b.h1('ディストリビューションの運用管理')

    b.h2('基本操作')
    b.table(
        ['操作', 'コマンド'],
        [
            ['一覧表示', 'wsl -l -v'],
            ['インストール可能な一覧', 'wsl --list --online'],
            ['起動', 'wsl -d <名前>'],
            ['コマンドを 1 回だけ実行', 'wsl -d <名前> -- <コマンド>'],
            ['停止（個別）', 'wsl --terminate <名前>'],
            ['停止（全体・VM ごと）', 'wsl --shutdown'],
            ['既定の変更', 'wsl --set-default <名前>'],
            ['削除', 'wsl --unregister <名前>'],
            ['実行中の確認', 'wsl -l --running'],
            ['既定ユーザーの変更', 'wsl --manage <名前> --set-default-user <ユーザー>'],
        ],
        widths=[30, 70], caption='表6-1　ディストリビューションの基本操作')

    b.note('wsl --unregister は VHDX ごと削除する。'
           '実行すると、そのディストリビューション内の'
           'データはすべて失われ、復元できない。'
           '実行前に必ずエクスポートを取得すること。', kind='warn')

    b.h2('エクスポートとインポート（バックアップ・複製）')
    b.para('学習環境では「壊して直す」演習が重要である。'
           '壊す前にエクスポートを取り、失敗したら戻せる'
           '状態を作ってから作業する習慣をつける。')
    b.code('''# PowerShell
# 1. バックアップ（tar 形式。停止してから実行する）
wsl --terminate OracleLinux_9_1
mkdir C:\\wsl-backup -Force
wsl --export OracleLinux_9_1 C:\\wsl-backup\\ol91_20260922.tar

# 2. 復元（別名でインポートすれば複製になる）
wsl --import OL91-Lab C:\\wsl\\OL91-Lab C:\\wsl-backup\\ol91_20260922.tar --version 2

# 3. VHDX 形式でのエクスポート（より高速。新しい WSL で利用可能）
wsl --export OracleLinux_9_1 C:\\wsl-backup\\ol91.vhdx --vhd
wsl --import-in-place OL91-Lab2 C:\\wsl-backup\\ol91.vhdx

# 4. 確認
wsl -l -v''',
           caption='リスト6-1　エクスポートとインポート')

    b.note('--import でインポートしたディストリビューションは'
           '既定ユーザーが root になる。'
           '一般ユーザーに変更するには、'
           '/etc/wsl.conf の [user] default を設定するか、'
           'wsl --manage <名前> --set-default-user <ユーザー> を実行する。')

    b.h2('ディスク使用量の管理')
    b.code('''# VHDX の場所を確認
(Get-ChildItem -Path "$env:LOCALAPPDATA\\Packages" -Recurse -Filter "ext4.vhdx" `
  -ErrorAction SilentlyContinue).FullName

# WSL 内でファイルを削除しても VHDX は自動で縮まない
# → sparseVhd を有効にするか、手動で圧縮する

# 手動圧縮（diskpart）
wsl --shutdown
diskpart
#   select vdisk file="<VHDX のフルパス>"
#   attach vdisk readonly
#   compact vdisk
#   detach vdisk
#   exit

# 新しい WSL では以下が使える
wsl --manage <名前> --set-sparse true''',
           caption='リスト6-2　VHDX の容量管理')

    b.h2('学習用ディストリビューションの分離')
    b.para('本番手順書の練習では、パッケージの追加、'
           'systemd の有効化、カーネルの入れ替えなど'
           '環境を大きく変える操作を行う。'
           '普段使いの環境とは分けることを強く推奨する。')
    b.code('''# 学習専用の環境を作る
wsl --export OracleLinux_9_1 C:\\wsl-backup\\base.tar
wsl --import NetAppLab C:\\wsl\\NetAppLab C:\\wsl-backup\\base.tar --version 2
wsl -d NetAppLab

# 壊したらやり直す
wsl --unregister NetAppLab
wsl --import NetAppLab C:\\wsl\\NetAppLab C:\\wsl-backup\\base.tar --version 2''',
           caption='リスト6-3　学習専用環境の作成とリセット')

    # ================================================== 第7章
    b.h1('WSL 上での Linux サーバー基礎演習')

    b.para('本番手順書の第5章〜第8章に相当する内容を'
           'WSL 上で練習する。ただし WSL は通常の'
           'Linux サーバーではないため、'
           '再現できる項目とできない項目がある。')

    b.h2('再現可否の整理')
    b.table(
        ['本番手順書の項目', 'WSL での再現', '補足'],
        [
            ['dnf によるパッケージ管理', '完全に再現可能', '―'],
            ['systemd によるサービス管理',
             '再現可能（wsl.conf で systemd を有効化した場合）',
             '一部のユニットは起動に失敗する'],
            ['ユーザー・グループ・sudo', '完全に再現可能', '―'],
            ['SSH サーバーの設定', '再現可能',
             'ポート競合に注意。NAT モードでは'
             'Windows 側から localhost:<ポート> で接続できる'],
            ['ログ（journald / rsyslog）', 'おおむね再現可能',
             'systemd 有効化が前提'],
            ['ネットワーク設定（nmcli）', '再現できない',
             'WSL のネットワークは WSL が管理する。'
             'NetworkManager は導入しても機能しない'],
            ['ファイアウォール（firewalld）', '実質的に再現できない',
             'WSL の NAT 層が前段にあり、'
             '期待どおりに機能しない'],
            ['SELinux', '再現できない',
             'WSL カーネルは SELinux を有効にしていない'],
            ['LVM', '限定的',
             'ループバックデバイスを使えば操作の練習はできる'],
            ['XFS の作成・拡張', '限定的',
             'ループバックデバイス上で練習可能'],
            ['kdump', '再現できない', 'WSL カーネルには該当機能がない'],
            ['chrony による時刻同期', '再現できない',
             '時刻は Windows ホストと同期される'],
        ],
        widths=[28, 26, 46], caption='表7-1　本番手順書の項目の WSL 再現可否')

    b.h2('演習：パッケージ管理と systemd')
    b.code('''# systemd を有効化済みであることを確認
ps -p 1 -o comm=
systemctl is-system-running

# パッケージの導入
sudo dnf -y install nfs-utils cifs-utils autofs bash-completion \\
                    lsof sg3_utils tree jq python3-pip

# サービスの操作
sudo systemctl enable --now rpcbind
systemctl status rpcbind
systemctl list-units --type=service --state=running
systemctl --failed

# 起動時間の分析（本番手順書 第8章の内容）
systemd-analyze blame | head -10''',
           caption='リスト7-1　パッケージ管理と systemd の演習')

    b.h2('演習：ユーザーと sudo')
    b.code('''# 運用管理者アカウントの作成（本番手順書 第6章に相当）
sudo useradd -m -G wheel opsadmin
sudo passwd opsadmin

# sudo 権限の確認
sudo -l -U opsadmin
sudo visudo -c

# SSH 鍵の作成と配置
ssh-keygen -t ed25519 -C "opsadmin@lab"
sudo mkdir -p /home/opsadmin/.ssh
sudo cp ~/.ssh/id_ed25519.pub /home/opsadmin/.ssh/authorized_keys
sudo chown -R opsadmin:opsadmin /home/opsadmin/.ssh
sudo chmod 700 /home/opsadmin/.ssh
sudo chmod 600 /home/opsadmin/.ssh/authorized_keys''',
           caption='リスト7-2　ユーザーと sudo の演習')

    b.h2('演習：ループバックデバイスによる LVM と XFS')
    b.para('WSL には物理ディスクがないが、'
           'ファイルをループバックデバイスとして'
           'アタッチすれば LVM と XFS の操作を練習できる。'
           '本番手順書の第7章に相当する演習である。')
    b.code('''sudo dnf -y install lvm2 xfsprogs

# 1GB のファイルを 2 つ作り、ループバックデバイスにする
cd /var/tmp
sudo dd if=/dev/zero of=disk1.img bs=1M count=1024
sudo dd if=/dev/zero of=disk2.img bs=1M count=1024
sudo losetup -fP disk1.img
sudo losetup -fP disk2.img
losetup -a

# LVM の操作（/dev/loop0, /dev/loop1 は losetup -a の出力に合わせる）
sudo pvcreate /dev/loop0 /dev/loop1
sudo vgcreate vg_lab /dev/loop0
sudo lvcreate -L 512M -n lv_data vg_lab
sudo mkfs.xfs /dev/vg_lab/lv_data

sudo mkdir -p /data/lab
sudo mount /dev/vg_lab/lv_data /data/lab
df -hT /data/lab

# 拡張の演習（本番と同じ手順）
sudo vgextend vg_lab /dev/loop1
sudo lvextend -L +512M /dev/vg_lab/lv_data
sudo xfs_growfs /data/lab
df -hT /data/lab

# 後片付け
sudo umount /data/lab
sudo lvremove -y /dev/vg_lab/lv_data
sudo vgremove -y vg_lab
sudo pvremove -y /dev/loop0 /dev/loop1
sudo losetup -d /dev/loop0 /dev/loop1
sudo rm -f /var/tmp/disk1.img /var/tmp/disk2.img''',
           caption='リスト7-3　LVM と XFS の演習')

    b.note('この演習は、本番手順書の「リスト7-1 LVM の基本操作」と'
           '同じコマンドを、同じ順序で実行している。'
           '本番作業の前にここで一通り流しておくと、'
           'コマンドの意味と出力の読み方が身につく。')

    b.h2('演習：SSH サーバー')
    b.code('''sudo dnf -y install openssh-server

# WSL の既定ポートと衝突しないよう 2222 にする
sudo sed -i 's/^#Port 22/Port 2222/' /etc/ssh/sshd_config

# 本番手順書 第6章のハードニング設定を適用してみる
sudo tee /etc/ssh/sshd_config.d/50-hardening.conf > /dev/null <<'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
AllowGroups wheel
EOF

sudo sshd -t && sudo systemctl enable --now sshd
systemctl status sshd

# Windows 側から接続する（PowerShell）
#   ssh -p 2222 -i <秘密鍵> opsadmin@localhost''',
           caption='リスト7-4　SSH サーバーの演習')

    b.note('NAT モードでは、WSL 内の待受ポートに'
           'Windows 側から localhost 経由でアクセスできる'
           '（WSL のポートフォワード機能による）。'
           'LAN 上の他マシンから接続したい場合は'
           'ミラーモードに切り替えるか、'
           'netsh interface portproxy でポート転送を設定する。')
