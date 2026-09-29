# -*- coding: utf-8 -*-
"""WSL 学習環境ガイド 第8章〜第16章"""


def build(b):
    # ================================================== 第8章
    b.h1('WSL で NetApp をどこまで扱えるか')

    b.h2('可否判定の結論')
    b.para('第3章の実測結果から、WSL と NetApp の'
           '組み合わせについて次のように判定する。')

    b.table(
        ['方式', '内容', '本端末での可否', '章'],
        [
            ['方式A', 'WSL を NFS クライアントとして\n'
                      'ONTAP のボリュームをマウントする',
             '可能（実機 ONTAP への到達性が必要）', '第9章'],
            ['方式B', 'WSL 内に NFS サーバーを立て、\n'
                      'ONTAP の代替として演習する',
             '可能（ONTAP 不要。完全にローカルで完結）', '第10章'],
            ['方式C', 'WSL を ONTAP の管理・自動化ホストにする\n'
                      '（REST API / Python / Ansible / Harvest）',
             '可能（実機または評価環境への到達性が必要）', '第11章'],
            ['方式D', 'iSCSI / NVMe-oF / マルチパスを扱う',
             '可能（カーネル 6.18 系）。\n'
             'ターゲットも WSL 内に立てられるため ONTAP 不要', '第12章'],
            ['方式E', 'ONTAP Simulator / ONTAP Select を動かす',
             'WSL 上では不可。別のハイパーバイザーが必要で、\n'
             '本端末のスペックでは制約が大きい', '第13章'],
        ],
        widths=[8, 34, 42, 16], caption='表8-1　方式別の可否判定',
        align_center_cols=[0, 3])

    b.h2('可否はカーネル構成で決まる')
    b.para('iSCSI を使うには、ユーザー空間のツール'
           '（iscsiadm）とカーネル側のドライバ'
           '（iscsi_tcp / scsi_transport_iscsi）の両方が必要である。'
           'パッケージを入れただけではカーネルが応じないため、'
           '「コマンドは動くが接続できない」という状態になりうる。'
           'したがって演習の前に、必ずカーネル構成を確認する。')

    b.code('''# 1. パッケージを入れる
sudo dnf -y install iscsi-initiator-utils device-mapper-multipath nvme-cli

# 2. カーネルが対応しているかを確認する（これが本質）
zcat /proc/config.gz | grep -E "^CONFIG_(ISCSI_TCP|SCSI_ISCSI_ATTRS|NVME_TCP|DM_MULTIPATH)="

# 本端末（カーネル 6.18.33.2）の出力
# CONFIG_SCSI_ISCSI_ATTRS=y
# CONFIG_ISCSI_TCP=m
# CONFIG_NVME_TCP=m
# CONFIG_DM_MULTIPATH=m

# 3. モジュールが存在し、実際に読み込めるかを確認する
find /lib/modules/$(uname -r) -name "*iscsi*"
sudo modprobe iscsi_tcp && lsmod | grep iscsi''',
           caption='リスト8-1　カーネル側の対応状況を確認する')

    b.table(
        ['カーネル', '判定', '根拠'],
        [
            ['5.15 系\n（WSL 2.4 世代）', '使えない',
             'CONFIG_ISCSI_TCP / NVME_TCP / DM_MULTIPATH がいずれも'
             'is not set。ロード可能モジュールも 14 個しかなく、'
             'ストレージ系は含まれない。'
             'discovery は TCP 通信なので成功することがあるが、'
             'login してもカーネルが SCSI デバイスを生成できず '
             '/dev/sd* が現れない'],
            ['6.18 系\n（WSL 2.7 世代）', '使える',
             'いずれも =m でモジュールとして提供され、961 個の'
             'モジュールに含まれる。modprobe で実際に読み込める'],
        ],
        widths=[14, 10, 76], caption='表8-2　カーネル版数による可否の違い')

    b.note('「コマンドが実行できること」と'
           '「機能が動作すること」は別である。'
           'これはストレージの学習で最初につまずく点であり、'
           'カーネル構成を確認する習慣を身につける'
           '良い教材でもある。'
           '本書の判定も、読む時点の WSL 版数によっては'
           '変わっている可能性がある。')

    b.h2('WSL を学習に使う意義')
    b.para('ONTAP 本体を動かせないという制約は残るが、'
           'WSL には学習環境として次の利点がある。')
    b.bullets([
        '起動が数秒で終わる。仮想マシンを立ち上げる手間がない。',
        'エクスポート／インポートで環境のリセットが数分で済む。'
        '壊す前提の演習に向いている。',
        'Windows 側のエディタやブラウザとシームレスに併用できる。',
        'NFS、iSCSI、NVMe-oF、Python、Ansible、Docker といった'
        'ONTAP 運用で実際に使う道具立てがそのまま動く。',
        'ターゲット側（LIO）も同じ環境に立てられるため、'
        'ストレージ装置の役とホストの役の両方を体験できる。',
        'カーネル構成という、普段は意識しない層を'
        '目に見える形で学べる。',
    ])

    # ================================================== 第9章
    b.h1('演習A：WSL を NFS クライアントにする')

    b.para('ONTAP の実機または評価環境がある場合、'
           'WSL からそのボリュームを NFS でマウントできる。'
           '本番手順書の第20章と同じ手順が'
           'そのまま実行できる。')

    b.h2('前提')
    b.bullets([
        'ONTAP 側で NFS が有効な SVM とボリュームがあること',
        'エクスポートポリシーに WSL の IP が登録されていること',
        'WSL から ONTAP のデータ LIF へ IP 到達性があること',
    ])

    b.note('NAT モードの WSL は、Windows ホストの背後にある'
           'プライベート IP（本端末では 192.168.45.119/20）を持つ。'
           'ONTAP 側のエクスポートポリシーには、'
           'この WSL の IP ではなく Windows ホストの IP が'
           '送信元として見える場合がある。'
           'どちらが見えているかは ONTAP 側の'
           '「vserver export-policy rule show」と'
           'アクセス失敗ログで確認する。'
           'ミラーモードにすると Windows ホストと'
           '同じ IP になるため、この曖昧さがなくなる。')

    b.h2('手順')
    b.code('''# 1. パッケージの導入
sudo dnf -y install nfs-utils
sudo systemctl enable --now rpcbind

# 2. カーネルが NFS に対応していることを確認
grep -E "nfs|nfs4" /proc/filesystems
# nodev nfs
# nodev nfs4

# 3. エクスポートの確認（NFSv3）
showmount -e 192.168.20.28

# 4. マウント（本番手順書と同じオプション）
sudo mkdir -p /data/appdata
sudo mount -t nfs -o vers=4.1,hard,rsize=65536,wsize=65536,nconnect=4,noatime \\
  192.168.20.28:/appdata /data/appdata

# 5. 確認
mount | grep appdata
nfsstat -m
df -hT /data/appdata

# 6. 読み書きテスト
sudo touch /data/appdata/.writetest && sudo rm -f /data/appdata/.writetest \\
  && echo "write OK"''',
           caption='リスト9-1　ONTAP ボリュームの NFS マウント')

    b.h2('WSL 固有の注意点')
    b.table(
        ['項目', '注意点'],
        [
            ['NFSv4.2', 'カーネル 6.18 系では CONFIG_NFS_V4_2=y のため使える。'
                        '5.15 系では無効なので vers=4.1 を明示する。'
                        'いずれにせよ vers は明示するのが望ましい'],
            ['nconnect', 'kernel 5.3 以降で利用可能。'
                         '本端末の 6.18 系でも 5.15 系でも使える'],
            ['/etc/fstab',
             'wsl.conf の automount.mountFsTab が true（既定）なら'
             '起動時に処理される。ただし ONTAP が起動時に'
             '到達不能だと起動が遅くなるため、'
             '学習環境では手動マウントか autofs を推奨'],
            ['ファイアウォール',
             'WSL の NAT 層と Windows Defender ファイアウォールの'
             '両方を通過する必要がある。'
             '.wslconfig の firewall=true の場合、'
             'Windows 側の規則が適用される'],
            ['Kerberos NFS',
             'CONFIG_SUNRPC_GSS があるので技術的には可能。'
             'ただし WSL の時刻・ホスト名・DNS の扱いが'
             '通常の Linux と異なるため難易度が高い'],
        ],
        widths=[16, 84], caption='表9-1　WSL での NFS マウントの注意点')

    # ================================================== 第10章
    b.h1('演習B：WSL 内に NFS サーバーを立てる')

    b.para('ONTAP の実機がなくても、WSL のカーネルは'
           'NFS サーバー機能（CONFIG_NFSD）を持つため、'
           'WSL 内に NFS サーバーを立てて'
           'マウント・エクスポート・権限の演習ができる。'
           'ONTAP のエクスポートポリシーに相当する概念を'
           'Linux の /etc/exports で体験する演習である。')

    b.h2('構成')
    b.table(
        ['役割', 'ディストリビューション', '備考'],
        [
            ['NFS サーバー（ONTAP 役）', 'AlmaLinux-9',
             '/srv/nfs をエクスポートする'],
            ['NFS クライアント（業務サーバー役）', 'OracleLinux_9_1',
             'マウントして読み書きする'],
        ],
        widths=[30, 28, 42], caption='表10-1　演習の構成')

    b.note('WSL2 の全ディストリビューションは同一 VM・'
           '同一ネットワーク名前空間で動作する。'
           'そのため両者は同じ IP を共有し、'
           '127.0.0.1（localhost）で通信できる。'
           'これは通常の 2 台構成とは異なる点であり、'
           '「ネットワーク経路の障害」は再現できない。'
           'エクスポートと権限の学習に絞った演習と理解すること。')

    b.h2('サーバー側の設定')
    b.code('''# AlmaLinux-9 側で実行
wsl -d AlmaLinux-9

sudo dnf -y install nfs-utils

# systemd を有効にしていない場合は先に第5章の手順を実施する
ps -p 1 -o comm=

sudo mkdir -p /srv/nfs/appdata
sudo chmod 0755 /srv/nfs/appdata
echo "hello from nfs server" | sudo tee /srv/nfs/appdata/README

# エクスポートの定義
#   ONTAP の export-policy rule に相当する
sudo tee /etc/exports > /dev/null <<'EOF'
/srv/nfs/appdata  127.0.0.1(rw,sync,no_subtree_check,no_root_squash)
/srv/nfs/appdata  192.168.0.0/16(rw,sync,no_subtree_check,root_squash)
EOF

sudo systemctl enable --now nfs-server
sudo exportfs -ra
sudo exportfs -v
systemctl status nfs-server --no-pager''',
           caption='リスト10-1　NFS サーバーの構築')

    b.h2('クライアント側からのマウント')
    b.code('''# OracleLinux_9_1 側で実行（別のターミナル）
wsl -d OracleLinux_9_1

sudo dnf -y install nfs-utils
sudo systemctl enable --now rpcbind

showmount -e 127.0.0.1

sudo mkdir -p /mnt/nfslab
sudo mount -t nfs -o vers=4.1,hard,noatime 127.0.0.1:/srv/nfs/appdata /mnt/nfslab

cat /mnt/nfslab/README
sudo touch /mnt/nfslab/from-client && ls -l /mnt/nfslab/

nfsstat -m
findmnt /mnt/nfslab''',
           caption='リスト10-2　クライアントからのマウント')

    b.h2('ONTAP との対応関係')
    b.table(
        ['Linux NFS サーバー', 'ONTAP での対応概念', '説明'],
        [
            ['/etc/exports の行', 'エクスポートポリシー',
             'どのパスを誰に公開するかの定義'],
            ['クライアント指定（IP / サブネット）', 'clientmatch',
             'アクセス元の限定'],
            ['rw / ro', 'rwrule / rorule',
             '読み書きの可否と認証方式'],
            ['root_squash / no_root_squash', 'superuser',
             'クライアントの root を root として扱うか'],
            ['anonuid / anongid', 'anon',
             'マップ先の UID / GID'],
            ['sec=sys / krb5', 'rorule / rwrule の sys / krb5',
             '認証方式'],
            ['exportfs -ra', 'export-policy rule の変更反映',
             '設定の再読み込み'],
            ['exportfs -v', 'vserver export-policy rule show',
             '現在の公開状態の確認'],
        ],
        widths=[28, 26, 46], caption='表10-2　Linux NFS と ONTAP の概念対応')

    b.h2('権限の演習')
    b.para('NFS で最もつまずくのは権限である。'
           '本番手順書の表20-4 にある症状を'
           'ここで意図的に発生させて学ぶ。')
    b.code('''# 【演習1】root_squash の挙動を確認する
# サーバー側：root_squash に変更
sudo sed -i 's/no_root_squash/root_squash/' /etc/exports
sudo exportfs -ra

# クライアント側：root で書き込むと nobody になる
sudo touch /mnt/nfslab/rootfile
ls -ln /mnt/nfslab/rootfile
#   所有者が 65534（nobody）になっていることを確認

# 【演習2】アクセス元を限定して弾かれることを確認する
# サーバー側：許可しないアドレスだけにする
sudo tee /etc/exports > /dev/null <<'EOF'
/srv/nfs/appdata  10.99.99.0/24(rw,sync,no_subtree_check)
EOF
sudo exportfs -ra

# クライアント側：マウントが失敗する
sudo umount /mnt/nfslab
sudo mount -t nfs -o vers=4.1 127.0.0.1:/srv/nfs/appdata /mnt/nfslab
#   mount.nfs: access denied by server while mounting

# 【演習3】UID 不一致の挙動
# サーバー側でファイルを作り、クライアント側の別 UID から触る
sudo useradd -u 5001 testuser1
sudo -u testuser1 touch /srv/nfs/appdata/uidtest
ls -ln /srv/nfs/appdata/uidtest''',
           caption='リスト10-3　NFS 権限の演習')

    b.note('演習3 で確認できるとおり、NFS（AUTH_SYS）は'
           'UID / GID の数値をそのまま信頼する。'
           'サーバーとクライアントで同じ UID が'
           '違う人を指していれば、そのまま権限が通ってしまう。'
           'これが本番手順書の第20章で'
           'Kerberos を推奨している理由である。')

    b.h2('後片付け')
    b.code('''# クライアント側
sudo umount /mnt/nfslab

# サーバー側
sudo systemctl disable --now nfs-server
sudo rm -f /etc/exports
sudo rm -rf /srv/nfs''',
           caption='リスト10-4　演習環境の後片付け')

    # ================================================== 第11章
    b.h1('演習C：WSL を ONTAP の管理・自動化ホストにする')

    b.para('これが WSL の最も実用的な使い道である。'
           'ONTAP の運用自動化（本番手順書 第33章）で使う'
           '道具はすべて WSL 上で動作し、'
           'カーネルの制約を受けない。')

    b.h2('環境の準備')
    b.code('''sudo dnf -y install python3 python3-pip git jq curl

python3 -m venv ~/venv-ontap
source ~/venv-ontap/bin/activate

pip install --upgrade pip
pip install netapp-ontap requests urllib3 tabulate

python3 -c "import netapp_ontap; print(netapp_ontap.__version__)"''',
           caption='リスト11-1　Python 環境の準備')

    b.note('netapp-ontap パッケージは ONTAP のバージョンに'
           '対応した版がある（9.17.1、9.18.1、9.19.1 など）。'
           '接続先に合わせて "pip install netapp-ontap==9.17.1.0" の'
           'ようにバージョンを指定する。')

    b.h2('REST API の疎通確認')
    b.code('''# 最も基本的な呼び出し
curl --request GET \\
  "https://cluster1-mgmt.example.local/api/cluster?fields=version" \\
  --user admin:password | jq .

# 自己署名証明書の検証環境では -k を付ける（本番では使わない）
curl -k --request GET \\
  "https://192.168.10.20/api/cluster?fields=version,name" \\
  --user admin:password | jq .

# ノード一覧
curl -k -s --user admin:password \\
  "https://192.168.10.20/api/cluster/nodes?fields=name,model,version,state" \\
  | jq -r '.records[] | "\\(.name)\\t\\(.model)\\t\\(.state)"' ''',
           caption='リスト11-2　REST API の疎通確認')

    b.h2('Python による容量レポート')
    b.code('''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ONTAP 容量レポート（学習用）"""
import os
from netapp_ontap import config, HostConnection
from netapp_ontap.resources import Aggregate, Volume

config.CONNECTION = HostConnection(
    os.environ["ONTAP_HOST"],
    username=os.environ["ONTAP_USER"],
    password=os.environ["ONTAP_PASS"],
    verify=False,          # 学習環境のみ。本番では True
)

print("=== ローカル階層 ===")
for aggr in Aggregate.get_collection(fields="name,space.block_storage,state"):
    bs = aggr.space.block_storage
    pct = bs.used * 100 / bs.size
    print(f"{aggr.name:24s} {aggr.state:8s} {pct:5.1f}%  "
          f"{bs.used/10244:7.2f} / {bs.size/10244:7.2f} TiB")

print()
print("=== ボリューム（使用率 70% 超） ===")
rows = []
for vol in Volume.get_collection(fields="name,svm.name,space.size,space.used,state"):
    if not hasattr(vol, "space"):
        continue
    pct = vol.space.used * 100 / vol.space.size
    if pct > 70:
        rows.append((pct, vol.svm.name, vol.name, vol.space.size))
for pct, svm, name, size in sorted(rows, reverse=True):
    print(f"{pct:5.1f}%  {svm}/{name}  ({size/10243:.0f} GiB)")''',
           caption='リスト11-3　容量レポートスクリプト')

    b.code('''export ONTAP_HOST=192.168.10.20
export ONTAP_USER=monitor01
read -s ONTAP_PASS && export ONTAP_PASS

python3 capacity_report.py''',
           caption='リスト11-4　スクリプトの実行')

    b.h2('Ansible による構成管理')
    b.code('''sudo dnf -y install ansible-core
pip install netapp-lib requests
ansible-galaxy collection install netapp.ontap

ansible-galaxy collection list | grep netapp''',
           caption='リスト11-5　Ansible の準備')

    b.code('''---
# ontap_info.yml : クラスタ情報の取得（読み取りのみ・安全）
- name: Gather ONTAP info
  hosts: localhost
  gather_facts: false
  collections:
    - netapp.ontap

  tasks:
    - name: Get cluster info
      na_ontap_rest_info:
        hostname: "{{ lookup('env','ONTAP_HOST') }}"
        username: "{{ lookup('env','ONTAP_USER') }}"
        password: "{{ lookup('env','ONTAP_PASS') }}"
        https: true
        validate_certs: false
        gather_subset:
          - cluster_node_info
          - storage_aggregate_info
          - volume_info
      register: ontap_info

    - name: Show aggregates
      debug:
        var: ontap_info.ontap_info.storage_aggregate_info''',
           caption='リスト11-6　Ansible での情報取得')

    b.code('''ansible-playbook ontap_info.yml''',
           caption='リスト11-7　プレイブックの実行')

    b.h2('PowerShell Toolkit（Windows 側 / WSL 側）')
    b.para('NetApp.ONTAP PowerShell Toolkit は'
           'Windows PowerShell で使うのが一般的だが、'
           'WSL 上の PowerShell（pwsh）でも利用できる。')
    b.code('''# Windows 側（PowerShell）
Install-Module -Name NetApp.ONTAP -Scope CurrentUser
Connect-NcController -Name 192.168.10.20 -Credential (Get-Credential) -HTTPS
Get-NcVol | Select-Object Name, Vserver, TotalSize, Used | Format-Table

# WSL 側に pwsh を入れる場合
curl -sSL https://packages.microsoft.com/config/rhel/9/prod.repo \\
  | sudo tee /etc/yum.repos.d/microsoft.repo
sudo dnf -y install powershell
pwsh -c 'Install-Module NetApp.ONTAP -Scope CurrentUser -Force' ''',
           caption='リスト11-8　PowerShell Toolkit の利用')

    b.h2('Harvest + Prometheus + Grafana（Docker）')
    b.para('本端末には Docker Desktop が導入されており、'
           'WSL 統合が有効になっている。'
           'NetApp Harvest による性能可視化基盤を'
           'コンテナで立ち上げて学習できる。')
    b.code('''# docker-compose.yml
version: "3"
services:
  harvest:
    image: ghcr.io/netapp/harvest:latest
    container_name: harvest
    ports: ["12990:12990"]
    volumes:
      - ./harvest.yml:/opt/harvest/harvest.yml:ro
    restart: unless-stopped

  prometheus:
    image: prom/prometheus:latest
    container_name: prometheus
    ports: ["9090:9090"]
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
    restart: unless-stopped

  grafana:
    image: grafana/grafana:latest
    container_name: grafana
    ports: ["3000:3000"]
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin
    restart: unless-stopped''',
           caption='リスト11-9　Harvest 一式の docker-compose')

    b.code('''# harvest.yml（最小構成）
Exporters:
  prometheus1:
    exporter: Prometheus
    port: 12990

Defaults:
  collectors: [Rest, RestPerf]
  exporters: [prometheus1]
  use_insecure_tls: true

Pollers:
  lab_cluster:
    datacenter: lab
    addr: 192.168.10.20
    username: harvest_ro
    auth_style: basic_auth
    password: ""

# prometheus.yml
scrape_configs:
  - job_name: harvest
    static_configs:
      - targets: ["harvest:12990"]

# 起動
docker compose up -d
docker compose ps
# ブラウザで http://localhost:3000 （Grafana）を開く''',
           caption='リスト11-10　Harvest の設定と起動')

    b.note('Harvest 用の ONTAP アカウントは読み取り専用ロールで作成する。'
           '本番手順書のリスト26-4 を参照。'
           '学習環境であっても、本番クラスタに接続する場合は'
           '必ず readonly ロールを使うこと。')

    # ================================================== 第12章
    b.h1('演習D：iSCSI と NVMe-oF を WSL 内で実習する')

    b.para('カーネル 6.18 系の WSL2 は、iSCSI と NVMe-oF の'
           'イニシエータに加えて、LIO ターゲット'
           '（CONFIG_TARGET_CORE / CONFIG_ISCSI_TARGET / '
           'CONFIG_NVME_TARGET）も備えている。'
           'そのため ONTAP の実機がなくても、'
           'WSL 内にターゲットを立ててイニシエータから接続する'
           '一連の流れを実習できる。'
           '本番手順書 第21章・第22章のコマンドが'
           'そのまま通用する。')

    b.note('本章の手順は、本端末の NetAppLab'
           '（Oracle Linux 9.1 / カーネル 6.18.33.2）で'
           '実際に実行して確認した。'
           '出力例はすべて実機のものである。'
           'ただし 12.7 節に記すとおり、'
           'マルチパスの集約だけは WSL では成立しない。')

    b.h2('演習の構成')
    b.table(
        ['役割', '実体', 'ONTAP での対応'],
        [
            ['iSCSI ターゲット', 'LIO（targetcli）＋ 1GiB のファイル',
             'ONTAP の SVM と LUN'],
            ['ポータル', '127.0.0.1:3260 と 127.0.0.2:3260 の 2 つ',
             'iSCSI データ LIF（2 系統）'],
            ['イニシエータ', 'iscsi-initiator-utils（iscsiadm）',
             'Linux ホストの IQN'],
            ['ACL', 'イニシエータ IQN の登録', 'igroup へのイニシエータ追加'],
        ],
        widths=[18, 44, 38], caption='表12-1　演習Dの構成と ONTAP との対応')

    b.h2('事前確認')
    b.code('''# カーネルが対応しているか（ここが分かれ目）
zcat /proc/config.gz | grep -E "^CONFIG_(ISCSI_TCP|SCSI_ISCSI_ATTRS|TARGET_CORE|ISCSI_TARGET|NVME_TCP|NVME_TARGET|DM_MULTIPATH)="

# 期待する出力（カーネル 6.18.33.2）
# CONFIG_SCSI_ISCSI_ATTRS=y
# CONFIG_ISCSI_TCP=m
# CONFIG_TARGET_CORE=m
# CONFIG_ISCSI_TARGET=m
# CONFIG_NVME_TCP=m
# CONFIG_NVME_TARGET=m
# CONFIG_DM_MULTIPATH=m

# configfs が使えること（targetcli の前提）
stat -fc %T /sys/kernel/config      # configfs''',
           caption='リスト12-1　カーネル側の前提確認')

    b.note('出力が空、または "is not set" が並ぶ場合は'
           'カーネルが 5.15 系である。'
           'PowerShell（管理者）で wsl --update を実行し、'
           'wsl --shutdown してから再確認すること。'
           'それでも古いままなら 12.9 節のカスタムカーネルを検討する。')

    b.h2('iSCSI ターゲットの構築')
    b.code('''sudo dnf -y install targetcli iscsi-initiator-utils \\
                    device-mapper-multipath sg3_utils

sudo systemctl start target
systemctl is-active target          # active

# バックストア（1GiB のファイル）を作る = ONTAP のボリューム／LUN に相当
sudo mkdir -p /var/lib/target
sudo targetcli /backstores/fileio create disk1 /var/lib/target/disk1.img 1G
#   Created fileio disk1 with size 1073741824

# ターゲット（= SVM の iSCSI ターゲット）を作る
sudo targetcli /iscsi create iqn.2026-09.local.lab:target1
#   Created default portal listening on all IPs (0.0.0.0), port 3260.

# LUN をマッピングする
sudo targetcli /iscsi/iqn.2026-09.local.lab:target1/tpg1/luns \\
     create /backstores/fileio/disk1
#   Created LUN 0.''',
           caption='リスト12-2　LIO ターゲットの作成')

    b.h2('ポータルを 2 つにする')
    b.para('ONTAP では 2 つのサブネットに iSCSI LIF を置いて'
           '2 経路を作る。WSL ではループバックの'
           '127.0.0.1 と 127.0.0.2 を使うと、'
           '同じ LUN に対して 2 セッションを張れる。')
    b.code('''sudo targetcli /iscsi/iqn.2026-09.local.lab:target1/tpg1/portals \\
     delete 0.0.0.0 3260
sudo targetcli /iscsi/iqn.2026-09.local.lab:target1/tpg1/portals \\
     create 127.0.0.1 3260
sudo targetcli /iscsi/iqn.2026-09.local.lab:target1/tpg1/portals \\
     create 127.0.0.2 3260
sudo targetcli saveconfig''',
           caption='リスト12-3　ポータルを 2 系統にする')

    b.h2('イニシエータの登録と接続')
    b.code('''# イニシエータ名（IQN）を作る
#   WSL のイメージには initiatorname.iscsi が無いので自分で生成する
if [ ! -f /etc/iscsi/initiatorname.iscsi ]; then
  echo "InitiatorName=$(sudo /sbin/iscsi-iname)" | \\
    sudo tee /etc/iscsi/initiatorname.iscsi
fi
cat /etc/iscsi/initiatorname.iscsi
#   InitiatorName=iqn.1994-05.com.redhat:856694b41f1

# ACL に登録する（= ONTAP の igroup にイニシエータを追加するのと同じ）
INIT=$(grep InitiatorName /etc/iscsi/initiatorname.iscsi | cut -d= -f2)
sudo targetcli /iscsi/iqn.2026-09.local.lab:target1/tpg1/acls create "$INIT"
#   Created mapped LUN 0.
sudo targetcli saveconfig

sudo systemctl start iscsid

# 検出とログイン（本番手順書 第21章と同じコマンド）
sudo iscsiadm -m discovery -t sendtargets -p 127.0.0.1
sudo iscsiadm -m discovery -t sendtargets -p 127.0.0.2
#   127.0.0.1:3260,1 iqn.2026-09.local.lab:target1
#   127.0.0.2:3260,1 iqn.2026-09.local.lab:target1

sudo iscsiadm -m node -T iqn.2026-09.local.lab:target1 -l
#   Login to [...] successful.''',
           caption='リスト12-4　イニシエータの登録と接続')

    b.note('WSL のディストリビューションイメージには '
           '/etc/iscsi/initiatorname.iscsi が同梱されていない。'
           '通常のサーバーではパッケージ導入時に生成されるが、'
           'WSL では自分で iscsi-iname を実行して作る必要がある。'
           'これを飛ばすと ACL に登録する IQN が分からず、'
           'ログインが認証エラーになる。')

    b.h2('接続結果の確認')
    b.code('''sudo iscsiadm -m session
#   tcp: [1] 127.0.0.1:3260,1 iqn.2026-09.local.lab:target1 (non-flash)
#   tcp: [2] 127.0.0.2:3260,1 iqn.2026-09.local.lab:target1 (non-flash)

lsblk -o NAME,SIZE,TYPE,VENDOR,MODEL
#   sdg      1G disk LIO-ORG  disk1
#   sdh      1G disk LIO-ORG  disk1

# どのポータル経由のデバイスかを確認する
ls -l /dev/disk/by-path/
#   ip-127.0.0.1:3260-iscsi-iqn.2026-09.local.lab:target1-lun-0 -> ../../sdg

# LUN の識別子（ONTAP の serial-hex に相当）
sudo sg_inq -p 0x83 /dev/sdg
#   NAA 6, IEEE Company_id: 0x1405
#   [0x60014051ed5887b068e4a70a9f2abd05]

# ファイルシステムを作って使う
sudo mkfs.xfs /dev/sdg
sudo mkdir -p /mnt/lun0
sudo mount /dev/sdg /mnt/lun0
df -hT /mnt/lun0''',
           caption='リスト12-5　LUN の認識確認')

    b.para('ここまでで、本番手順書 第21章の'
           '「イニシエータ設定 → ターゲット検出 → ログイン → '
           'デバイス認識 → ファイルシステム作成」という流れを'
           '実機なしで一通り体験できる。')

    b.h2('マルチパスは WSL では成立しない')
    b.para('2 経路でログインすると /dev/sdg と /dev/sdh の'
           '2 つのデバイスが現れるが、これを '
           'dm-multipath が 1 つのデバイスに束ねることは'
           'WSL ではできない。理由は 2 つある。')

    b.table(
        ['障害', '内容', '回避可否'],
        [
            ['multipathd が起動しない',
             'multipathd.service に ConditionVirtualization=!container が'
             '設定されており、WSL では systemd-detect-virt が wsl を返すため'
             'ユニットがスキップされる',
             '回避できる（下記のドロップイン）'],
            ['パスが集約されない',
             'multipath はデバイスの WWID を udev の ID_SERIAL から得るが、'
             'WSL のディストリビューションイメージには udev '
             '（udevadm / scsi_id）が含まれない。'
             'sg_inq では NAA 識別子を読めるのに、'
             'multipath からは「no paths」と見える',
             '回避できない（本書の検証範囲では）'],
        ],
        widths=[20, 60, 20], caption='表12-2　WSL でマルチパスが動かない理由')

    b.code('''# multipathd の起動条件だけは外せる
sudo mkdir -p /etc/systemd/system/multipathd.service.d
sudo tee /etc/systemd/system/multipathd.service.d/override.conf <<EOF
[Unit]
ConditionVirtualization=
EOF
sudo systemctl daemon-reload
sudo systemctl start multipathd
systemctl is-active multipathd      # active

# しかしパスは集約されない
sudo multipath -ll                  # 出力なし
udevadm info --query=property --name=/dev/sdg
#   bash: udevadm: command not found   ← 原因はこれ''',
           caption='リスト12-6　multipathd の起動と、集約されない様子')

    b.note('Oracle Linux 9.1 の WSL イメージは systemd 250 を含むが、'
           'リポジトリの systemd-udev は 252 であり、'
           'ファイル競合で単体導入できない。'
           'ディストリビューション全体を dnf update してから'
           '導入すれば解決する可能性はあるが、'
           '本書では未検証である。'
           'マルチパスの挙動を学ぶには ONTAP の実機または '
           'Simulator が必要、というのが現時点の結論である。', kind='warn')

    b.h2('後片付け')
    b.code('''sudo umount /mnt/lun0 2>/dev/null
sudo iscsiadm -m node -T iqn.2026-09.local.lab:target1 -u
sudo iscsiadm -m node -T iqn.2026-09.local.lab:target1 -o delete
sudo targetcli clearconfig confirm=True
sudo systemctl stop target iscsid multipathd
sudo rm -f /var/lib/target/disk1.img''',
           caption='リスト12-7　演習環境の後片付け')

    b.note('学習用の NetAppLab で演習した場合は、'
           '後片付けの代わりに第6章のリセット'
           '（デスクトップの「⑤ リセット NetAppLab」）を'
           '実行するほうが確実である。'
           'パッケージの導入やサービスの変更ごと'
           '初期状態に戻せる。')

    b.h2('付録：古い WSL でカスタムカーネルを作る')
    b.para('カーネルが 5.15 系のまま更新できない事情がある場合は、'
           'カスタムカーネルをビルドして必要な構成を'
           '有効にする方法がある。'
           '手間は大きいが、.wslconfig の kernel / kernelModules で'
           '差し替えられる。')

    b.code('''# ビルド環境
sudo dnf -y groupinstall "Development Tools"
sudo dnf -y install ncurses-devel openssl-devel elfutils-libelf-devel \\
                    bc flex bison dwarves python3 rsync git perl pahole zstd

# ソース取得（ブランチ例: linux-msft-wsl-6.6.y / linux-msft-wsl-6.18.y）
git clone --depth 1 -b linux-msft-wsl-6.6.y \\
  https://github.com/microsoft/WSL2-Linux-Kernel.git
cd WSL2-Linux-Kernel
cp Microsoft/config-wsl .config

# 必要な構成を足す
cat >> .config <<EOF
CONFIG_SCSI_LOWLEVEL=y
CONFIG_SCSI_ISCSI_ATTRS=y
CONFIG_ISCSI_TCP=m
CONFIG_DM_MULTIPATH=m
CONFIG_SCSI_DH=y
CONFIG_SCSI_DH_ALUA=m
CONFIG_NVME_CORE=m
CONFIG_NVME_FABRICS=m
CONFIG_NVME_TCP=m
CONFIG_NFS_V4_2=y
CONFIG_TARGET_CORE=m
CONFIG_ISCSI_TARGET=m
EOF
make olddefconfig
make -j4
make modules_install INSTALL_MOD_PATH=~/work/modules-install''',
           caption='リスト12-8　カスタムカーネルのビルド（要点のみ）')

    b.code('''# C:\\Users\\<ユーザー名>\\.wslconfig
[wsl2]
kernel=C:\\\\Users\\\\HideoA\\\\wsl\\\\bzImage
kernelModules=C:\\\\Users\\\\HideoA\\\\wsl\\\\modules.vhdx''',
           caption='リスト12-9　.wslconfig への登録')

    b.note('kernelModules に指定できる VHDX は 1 つだけである。'
           '起動しなくなった場合は kernel / kernelModules 行を'
           'コメントアウトして wsl --shutdown すれば'
           '標準カーネルに戻る。'
           'なお WSL を 2.7 系に更新できるなら、'
           'この作業は不要である。')

    b.h1('演習E：ONTAP 本体を動かす')

    b.h2('選択肢の整理')
    b.table(
        ['方式', '実体', '入手条件', '本端末での可否'],
        [
            ['Simulate ONTAP\n（ONTAP Simulator）',
             'ONTAP を FreeBSD ベースの VM として動かす'
             '検証専用イメージ',
             'NetApp サポートサイトのアカウントが必要。'
             '無償でダウンロードできる',
             'WSL 上では不可。'
             'VMware Workstation などが別途必要。'
             '単体なら要件を満たしうる'],
            ['ONTAP Select',
             'ソフトウェア版 ONTAP（本番利用可能）',
             'NetApp サポートサイトのアカウントと'
             'EULA への同意。90 日評価ライセンスあり',
             '不可。本端末のハードウェアが要件を満たさない'],
            ['Cloud Volumes ONTAP',
             'クラウド上の ONTAP',
             'クラウドアカウントと課金',
             'ローカル端末は不要。クラウド利用料が発生する'],
            ['NetApp Lab on Demand',
             'NetApp が提供するオンラインラボ',
             'NetApp の顧客またはパートナーの資格情報',
             '端末スペックに依存しない。'
             '最も手軽な選択肢'],
        ],
        widths=[16, 26, 30, 28], caption='表13-1　ONTAP 検証環境の選択肢')

    b.h2('ONTAP Simulator の要件と本端末での評価')
    b.table(
        ['項目', 'Simulator の要件', '本端末', '判定'],
        [
            ['CPU', '64bit デュアルコア以上、VT-x 有効',
             'Intel N95（4 コア）、vmx 有効', '○'],
            ['メモリ', '1 インスタンスあたり 6GB。'
                       '2 インスタンスで 12GB',
             '15.8GB', '1 台なら○、2 台は△'],
            ['ディスク', '1 インスタンスあたり 40GB 以上。'
                         'シックプロビジョニングでは'
                         '1 ノードあたり最大 240GB 程度',
             'C ドライブ空き 111GB', '1 台なら○'],
            ['ハイパーバイザー',
             'VMware Workstation Pro / Player、'
             'VMware ESXi、VMware Fusion',
             'Hyper-V（WSL2 が使用中）',
             '△（VMware を WHP 経由で併用すると性能低下）'],
            ['入手', 'NetApp サポートサイトのアカウント',
             '―', '要確認'],
        ],
        widths=[12, 30, 26, 32], caption='表13-2　ONTAP Simulator の要件と本端末',
        align_center_cols=[3])

    b.note('ONTAP Simulator は VMware 形式で配布されており、'
           'Hyper-V には対応していない'
           '（Hyper-V のエミュレート NIC 用ドライバを持たず、'
           'OVF が e1000 を要求するため）。'
           'Hyper-V が有効な Windows 上で VMware Workstation を'
           '動かすと、WHP（Windows Hypervisor Platform）経由となり'
           '性能が大きく低下する。'
           'WSL2 を無効にすれば VMware がネイティブに動作するが、'
           '本書の他の演習ができなくなるため'
           '二者択一になる。', kind='warn')

    b.h2('ONTAP Select の要件と本端末での評価')
    b.table(
        ['ノードサイズ', 'CPU コア', 'メモリ', '必要ライセンス', '本端末'],
        [
            ['Small', '6 コア以上\n（4 コアを ONTAP Select が予約）',
             '24GB 以上\n（16GB を予約）',
             'Standard / Premium / Premium XL', '×（4 コア）'],
            ['Medium', '10 コア以上\n（8 コアを予約）',
             '72GB 以上\n（64GB を予約）',
             'Premium / Premium XL', '×'],
            ['Large', '（Medium より大）', '（Medium より大）',
             'Premium XL', '×'],
        ],
        widths=[14, 26, 22, 24, 14],
        caption='表13-3　ONTAP Select のノードサイズ別要件',
        align_center_cols=[4])

    b.para('ONTAP Select の対応ハイパーバイザーは次のとおり。')
    b.bullets([
        'KVM on RHEL 10.1 / 10.0 / 9.7 / 9.6 / 9.5 / 9.4 / 9.2 / '
        '9.1 / 9.0 / 8.8 / 8.7 / 8.6',
        'KVM on Rocky Linux 10.1 / 10.0 / 9.7 / 9.6 / 9.5 / 9.4 / '
        '9.3 / 9.2 / 9.1 / 9.0 / 8.9 / 8.8 / 8.7 / 8.6',
        'VMware ESXi 9.0 / 8.0 U3 / 8.0 U2 / 8.0 U1 / 8.0 GA',
    ])

    b.note('本端末の WSL には /dev/kvm が存在し、'
           'CONFIG_KVM_INTEL=y であるため、'
           '理屈のうえでは WSL 内で KVM ゲストを起動できる。'
           'しかし ONTAP Select の Small ノードは'
           '6 物理コアと 24GB メモリを要求するため、'
           '4 コア・15.8GB の本端末では要件を満たさない。'
           'また ONTAP Select は Deploy 管理ユーティリティ'
           '（別の Linux VM）も必要とするため、'
           'さらにリソースを消費する。')

    b.h2('現実的な推奨')
    b.numbers([
        'まずは NetApp Lab on Demand の利用資格があるかを確認する。'
        '端末スペックに依存せず、最新の ONTAP を'
        '実際に操作できる。ONTAP 自動化ドキュメントでも'
        'REST API の検証環境として案内されている。',
        '資格がない場合、ONTAP Simulator を'
        'メモリ 32GB 以上・8 コア以上の別端末に'
        'VMware Workstation で構築するのが次善の策である。'
        'その端末では Hyper-V と WSL2 を無効にする。',
        '本端末の WSL では、第9章〜第12章の演習に集中する。'
        '接続先が必要な演習（方式A、方式C）は、'
        '上記いずれかの ONTAP 環境が用意できてから実施する。',
        'ONTAP のコマンド体系そのものの学習は、'
        '本番手順書のコマンド一覧と'
        'NetApp の ONTAP コマンドリファレンスで'
        '実機なしでも進められる。',
    ])

    # ================================================== 第14章
    b.h1('学習ロードマップ')

    b.para('本書と本番手順書を使った 9 週間の学習計画を示す。'
           '1 週あたり 3〜5 時間を想定している。')

    b.table(
        ['週', 'テーマ', '実施内容', '参照'],
        [
            ['1', 'WSL の理解と構築',
             'WSL の更新、systemd 有効化、'
             '学習専用ディストリビューションの作成、'
             'エクスポート／インポートの練習',
             '本書 第2章〜第6章'],
            ['2', 'Linux サーバー基礎',
             'パッケージ管理、systemd、ユーザーと sudo、'
             'SSH ハードニング、ログ',
             '本書 第7章 ／\n本番手順書 第5章・第6章・第8章'],
            ['3', 'ストレージ基礎',
             'ループバックデバイスによる LVM と XFS、'
             'マウントオプション、fstab の検証',
             '本書 第7章 ／\n本番手順書 第7章'],
            ['4', 'NFS の理解',
             'WSL 内に NFS サーバーを構築、'
             'エクスポートと権限の演習、'
             'root_squash と UID 不一致の実験',
             '本書 第10章 ／\n本番手順書 第20章'],
            ['5', 'SAN の理解',
             'WSL 内に iSCSI ターゲットを構築、'
             'IQN・ACL・ポータル・LUN の対応関係、'
             'イニシエータからの接続とデバイス認識',
             '本書 第12章 ／\n本番手順書 第21章'],
            ['6', 'ONTAP の概念',
             'アーキテクチャ、SVM、ローカル階層、LIF、'
             'ボリュームの概念整理。'
             'コマンド体系の読み方',
             '本番手順書 第11章・第13章・第16章〜第19章'],
            ['7', 'ONTAP の操作（実機／ラボ）',
             'Lab on Demand または Simulator で'
             'クラスタ操作、SVM 作成、ボリューム作成、'
             'NFS エクスポート',
             '本番手順書 第13章〜第19章'],
            ['8', '自動化',
             'REST API の疎通、Python クライアントライブラリ、'
             'Ansible、Harvest の構築',
             '本書 第11章 ／\n本番手順書 第33章'],
            ['9', '運用',
             '日次点検項目の自動収集スクリプト作成、'
             'Snapshot とリストアの演習、'
             '障害時の切り分け手順の整理',
             '本番手順書 第25章〜第31章'],
        ],
        widths=[4, 16, 46, 34], caption='表14-1　9 週間の学習ロードマップ',
        align_center_cols=[0])

    b.h2('発展課題')
    b.bullets([
        'WSL 内に iSCSI ターゲットを立て、'
        'イニシエータから接続して LUN を使う（本書 第12章）。',
        'NVMe-oF ターゲット（nvmet）を WSL 内に立て、'
        'nvme connect で接続する。ONTAP の'
        'サブシステムとネームスペースに対応づけて理解する。',
        'ONTAP の日次点検スクリプトを Python で書き、'
        'HTML レポートを自動生成する。',
        'Ansible でボリューム払い出しを冪等に実装し、'
        '同じプレイブックを 2 回実行しても'
        '変更が発生しないことを確認する。',
        'Harvest + Grafana のダッシュボードを読み解き、'
        'どの指標が何を示しているかを整理する。',
        '本番手順書の第24章の fio 測定を'
        'WSL の NFS マウント上で実施し、'
        'nconnect の値を変えて差を測る。',
    ])

    # ================================================== 第15章
    b.h1('トラブルシューティング')

    b.table(
        ['症状', '原因', '対処'],
        [
            ['systemctl が「System has not been booted with systemd」'
             'と出る',
             'systemd が有効になっていない',
             '/etc/wsl.conf に [boot] systemd=true を記述し、'
             'wsl --terminate <名前> の後に再起動する'],
            ['wsl --shutdown しても VM が落ちない',
             'Docker Desktop など他のサービスが WSL を使用中',
             'Docker Desktop を終了してから再実行する'],
            ['WSL の IP が起動のたびに変わる',
             'NAT モードの仕様',
             '.wslconfig で networkingMode=mirrored にする'],
            ['Windows 側から WSL のサービスに\nアクセスできない',
             'NAT モードのポートフォワードが効いていない',
             'localhost:<ポート> で試す。'
             'それでも駄目なら mirrored モード、'
             'または netsh interface portproxy を使う'],
            ['mount: unknown filesystem type',
             'カーネルがそのファイルシステムに対応していない',
             'zcat /proc/config.gz で該当の CONFIG を確認する'],
            ['iscsiadm でログインしても /dev/sd* が出ない',
             'CONFIG_ISCSI_TCP が無効（カーネル 5.15 系）',
             'wsl --update でカーネル 6.18 系にする。'
             '更新できない場合のみ第12章付録のカスタムカーネル'],
            ['iscsiadm のログインが認証で失敗する',
             '/etc/iscsi/initiatorname.iscsi が無い',
             'iscsi-iname で生成し、ターゲット側の ACL に登録する'],
            ['multipathd が起動しない',
             'ユニットの ConditionVirtualization=!container',
             'ドロップインで条件を空にする（第12章 リスト12-6）'],
            ['multipath -ll に何も出ない',
             'WSL に udev が無く WWID を取得できない',
             'WSL では回避できない。マルチパスの学習は'
             'ONTAP 実機または Simulator で行う'],
            ['VHDX のサイズが増える一方',
             'WSL 内で削除しても VHDX は自動で縮まない',
             'sparseVhd を有効にする、または'
             'diskpart の compact vdisk で圧縮する'],
            ['dnf が遅い・失敗する',
             'DNS または プロキシの設定',
             '/etc/resolv.conf を確認。'
             '企業プロキシ環境では .wslconfig の'
             'autoProxy と /etc/dnf/dnf.conf の proxy を確認'],
            ['/mnt/c へのアクセスが遅い',
             '9p 経由のため',
             'WSL を更新して virtiofs にする。'
             '作業ファイルは Linux 側の ~/ に置く'],
            ['カスタムカーネルで WSL が起動しない\n（第12章付録を実施した場合）',
             'カーネルまたはモジュールの不整合',
             '.wslconfig の kernel / kernelModules 行を'
             'コメントアウトして wsl --shutdown'],
            ['メモリを使い切って Windows が重い',
             'WSL の既定割当が物理の 50%',
             '.wslconfig で memory を明示的に制限し、'
             'autoMemoryReclaim=gradual を設定する'],
            ['ディストリビューションが起動しない',
             '設定ファイルの構文エラーなど',
             'wsl --shutdown 後に再試行。'
             '駄目なら .wslconfig の safeMode=true で'
             '復旧モードに入る'],
        ],
        widths=[24, 24, 52], caption='表15-1　WSL のトラブルシューティング')

    b.h2('情報採取')
    b.code('''# PowerShell
wsl --version
wsl --status
wsl -l -v
Get-Content "$env:USERPROFILE\\.wslconfig"

# WSL 内
cat /etc/os-release
uname -a
ps -p 1 -o comm=
cat /etc/wsl.conf 2>/dev/null
free -h
df -hT
ip -br addr
wslinfo --networking-mode
zcat /proc/config.gz | grep -E "^CONFIG_(NFS|CIFS|ISCSI|NVME|DM_MULTIPATH|KVM)"
mount | grep -E "9p|virtiofs|drvfs"''',
           caption='リスト15-1　問い合わせ時に採取する情報')

    # ================================================== 第16章
    b.h1('出典一覧')

    b.para('本書の記述は、次の一次情報と'
           '本端末での実測結果に基づく。（参照日：2026年9月22日）')

    b.h2('Microsoft 公式ドキュメント')
    b.table(
        ['No', '資料名', 'URL'],
        [
            ['1', 'WSL ドキュメント（総覧）',
             'https://learn.microsoft.com/ja-jp/windows/wsl/'],
            ['2', 'WSL の詳細設定（.wslconfig / wsl.conf）',
             'https://learn.microsoft.com/ja-jp/windows/wsl/wsl-config'],
            ['3', 'WSL の基本的なコマンド',
             'https://learn.microsoft.com/ja-jp/windows/wsl/basic-commands'],
            ['4', 'WSL2 のネットワーク',
             'https://learn.microsoft.com/ja-jp/windows/wsl/networking'],
            ['5', 'WSL の systemd サポート',
             'https://learn.microsoft.com/ja-jp/windows/wsl/systemd'],
            ['6', 'microsoft/WSL（リリースノート）',
             'https://github.com/microsoft/WSL/releases'],
            ['7', 'microsoft/WSL2-Linux-Kernel（カーネルソース）',
             'https://github.com/microsoft/WSL2-Linux-Kernel'],
        ],
        widths=[5, 36, 59], caption='表16-1　Microsoft 公式ドキュメント',
        align_center_cols=[0], font_size=8)

    b.h2('NetApp 公式ドキュメント')
    b.table(
        ['No', '資料名', 'URL'],
        [
            ['8', 'ONTAP 9 ドキュメント',
             'https://docs.netapp.com/us-en/ontap/'],
            ['9', 'ONTAP 自動化（REST API）',
             'https://docs.netapp.com/us-en/ontap-automation/'],
            ['10', 'ONTAP REST API ラボリソース（Lab on Demand）',
             'https://docs.netapp.com/us-en/ontap-automation/'
             'get-started/labs.html'],
            ['11', 'ONTAP Python クライアントライブラリ',
             'https://docs.netapp.com/us-en/ontap-automation/python/'
             'learn-about-pcl.html'],
            ['12', 'NetApp ONTAP PowerShell Toolkit',
             'https://docs.netapp.com/us-en/ontap-automation/pstk/'
             'learn-about-pstk.html'],
            ['13', 'ONTAP Select の概要',
             'https://docs.netapp.com/us-en/ontap-select/'
             'concept_ots_overview.html'],
            ['14', 'ONTAP Select のハイパーバイザー／ハードウェア要件',
             'https://docs.netapp.com/us-en/ontap-select/'
             'reference_plan_ots_hardware.html'],
            ['15', 'ONTAP Select の評価ライセンス',
             'https://docs.netapp.com/us-en/ontap-select/'
             'concept_lic_evaluation.html'],
            ['16', 'ONTAP Select の KVM ホスト準備',
             'https://docs.netapp.com/us-en/ontap-select/'
             'kvm-host-configuration-and-preparation-checklist.html'],
            ['17', 'RHEL 10.x の NVMe-oF 構成',
             'https://docs.netapp.com/us-en/ontap-sanhost/'
             'nvme-rhel-10x.html'],
            ['18', 'NetApp Harvest（OSS）',
             'https://github.com/NetApp/harvest'],
            ['19', 'NetApp サポートサイト（Simulator の入手元）',
             'https://mysupport.netapp.com/'],
        ],
        widths=[5, 36, 59], caption='表16-2　NetApp 公式ドキュメント',
        align_center_cols=[0], font_size=8)

    b.h2('本端末での実測（2026年9月22日）')
    b.table(
        ['No', '実測内容', '実行したコマンド'],
        [
            ['20', 'WSL のバージョンとディストリビューション一覧',
             'wsl --version / wsl --status / wsl -l -v'],
            ['21', 'ハードウェア構成',
             'Get-CimInstance Win32_ComputerSystem / Win32_Processor'],
            ['22', 'カーネル版数と init プロセス',
             'uname -r / ps -p 1 -o comm='],
            ['23', 'カーネル構成',
             'zcat /proc/config.gz | grep -E "^CONFIG_..."'],
            ['24', '対応ファイルシステム', 'cat /proc/filesystems'],
            ['25', 'ロード可能モジュールの一覧',
             'find /lib/modules -name "*.ko*"'],
            ['26', '/dev/kvm の存在', 'ls -l /dev/kvm'],
            ['27', 'パッケージの入手可否',
             'dnf -q list --available <パッケージ名>'],
            ['28', 'ネットワークモードと IP',
             'wslinfo --networking-mode / ip -4 addr show'],
            ['29', 'Windows ドライブの共有方式',
             'mount | grep -E "9p|virtiofs"'],
            ['30', 'iSCSI ターゲットの構築と接続（v1.1 で追加）',
             'targetcli / iscsiadm / lsblk / sg_inq -p 0x83'],
            ['31', 'multipathd が起動しない原因',
             'systemctl status multipathd / systemd-detect-virt'],
            ['32', 'udev の不在',
             'command -v udevadm / rpm -q systemd-udev'],
        ],
        widths=[5, 40, 55], caption='表16-3　本端末での実測項目',
        align_center_cols=[0], font_size=8)

    b.note('本書のバージョン情報は 2026年9月22日時点のものである。'
           'WSL は更新が頻繁であり、カーネル版数と'
           '対応機能は更新のたびに変わりうる。'
           '現に本書 v1.0 から v1.1 の間に、'
           '同じ端末で iSCSI・NVMe-oF・マルチパスの可否が'
           '反転している（表3-6）。'
           '演習を始める前に、第3章リスト3-3 の手順で'
           '自分の環境のカーネル構成を必ず再確認すること。',
           kind='warn')
