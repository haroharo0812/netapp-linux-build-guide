# -*- coding: utf-8 -*-
"""第3部 Linux サーバーと NetApp の接続編（第20章〜第24章）"""


def build(b):
    # ================================================== 第20章
    b.h1('NFS 接続')

    b.h2('接続前の確認')
    b.table(
        ['No', '確認項目', 'ONTAP 側', 'Linux 側'],
        [
            ['1', 'NFS サービスが有効', 'vserver nfs show', '―'],
            ['2', 'データ LIF が up', 'network interface show', '―'],
            ['3', 'ボリュームがマウント済', 'volume show -fields junction-path', '―'],
            ['4', 'エクスポートポリシーが適用',
             'volume show -fields policy / export-policy rule show', '―'],
            ['5', 'nfs-utils が導入済', '―', 'rpm -q nfs-utils'],
            ['6', 'LIF へ疎通', 'network ping', 'ping / showmount'],
            ['7', 'ファイアウォール', '―', 'クライアント側は受信許可不要'],
        ],
        widths=[5, 26, 39, 30], caption='表20-1　NFS 接続前チェック',
        align_center_cols=[0])

    b.h2('Linux 側の準備')
    b.code('''# パッケージの導入
dnf -y install nfs-utils
systemctl enable --now rpcbind

# エクスポートの確認（NFSv3 の場合）
showmount -e 192.168.20.28

# NFSv4 の場合はルートからたどる
mkdir -p /mnt/probe
mount -t nfs -o vers=4.1 192.168.20.28:/ /mnt/probe
ls -l /mnt/probe
umount /mnt/probe''',
           caption='リスト20-1　NFS クライアントの準備と疎通確認')

    b.h2('マウントオプションの設計')
    b.table(
        ['オプション', '推奨値', '意味・設計意図'],
        [
            ['vers', '4.1（または 3）',
             '明示指定する。未指定だとネゴシエーション結果が'
             '環境で変わり、切り分けが難しくなる'],
            ['hard', 'hard（既定）',
             'サーバー応答が無い間 I/O を再試行し続ける。'
             'データ整合性を優先する用途では必須。'
             'soft はデータ破損リスクがあるため業務データでは使わない'],
            ['intr / nointr', '指定不要',
             '近年のカーネルでは無視される。'
             'hard マウント時の割り込みは既定で可能'],
            ['rsize / wsize', '65536',
             '読み書きの転送サイズ。ONTAP の既定と合わせる'],
            ['nconnect', '4〜8（NFSv3/v4.1、kernel 5.3 以降）',
             '1 つのマウントに対し複数 TCP コネクションを張る。'
             '単一クライアントのスループットが大きく向上する'],
            ['noatime', '付与',
             'アクセス時刻更新を止め、不要な書き込みを削減する'],
            ['_netdev', '付与',
             'ネットワーク起動後にマウントさせる。'
             'fstab 記述時は必須'],
            ['sec', 'sys（または krb5 / krb5i / krb5p）',
             'エクスポートポリシーの rorule / rwrule と一致させる'],
            ['lookupcache', '既定（all）',
             '整合性要件が厳しい共有では none を検討するが'
             '性能は大きく落ちる'],
        ],
        widths=[14, 20, 66], caption='表20-2　NFS マウントオプション')

    b.note('nconnect は単一クライアントからのスループットを'
           '引き上げる最も効果の大きいオプションである。'
           'ただし同一サーバーへの複数マウントで'
           '異なる nconnect 値を指定すると、'
           '最初のマウントの値が全体に適用される点に注意する。')

    b.h2('マウントの実行')
    b.code('''# 手動マウント（動作確認）
mkdir -p /data/appdata
mount -t nfs -o vers=4.1,hard,rsize=65536,wsize=65536,nconnect=4,noatime \\
  192.168.20.28:/appdata /data/appdata

# 確認
mount | grep appdata
nfsstat -m
df -hT /data/appdata

# 読み書きテスト
touch /data/appdata/.writetest && rm -f /data/appdata/.writetest && echo "write OK"''',
           caption='リスト20-2　NFS の手動マウント')

    b.code('''# /etc/fstab への登録
cat >> /etc/fstab <<'EOF'
192.168.20.28:/appdata  /data/appdata  nfs  vers=4.1,hard,rsize=65536,wsize=65536,nconnect=4,noatime,_netdev  0 0
EOF

# 検証（再起動前に必ず実行）
umount /data/appdata
mount -a
findmnt /data/appdata
systemctl daemon-reload''',
           caption='リスト20-3　fstab への登録')

    b.h2('autofs による自動マウント')
    b.para('常時マウントが不要な共有や、多数の共有を扱う場合は'
           'autofs を使う。NFS サーバー停止時の'
           'ハング影響を局所化できる利点もある。')
    b.code('''dnf -y install autofs

cat > /etc/auto.master.d/netapp.autofs <<'EOF'
/nas  /etc/auto.netapp  --timeout=300
EOF

cat > /etc/auto.netapp <<'EOF'
appdata  -fstype=nfs,vers=4.1,hard,nconnect=4,noatime  192.168.20.28:/appdata
share01  -fstype=nfs,vers=4.1,hard,nconnect=4,noatime  192.168.20.28:/share01
EOF

systemctl enable --now autofs
ls /nas/appdata          # アクセス時に自動マウントされる''',
           caption='リスト20-4　autofs の設定')

    b.h2('Kerberos 認証（krb5）')
    b.para('AUTH_SYS は UID/GID を信頼するだけの仕組みであり、'
           'クライアントを乗っ取られると任意のユーザーになりすませる。'
           'セキュリティ要件が高い環境では Kerberos を使用する。')
    b.code('''# Linux 側
dnf -y install krb5-workstation nfs-utils sssd-krb5
# /etc/krb5.conf を AD/KDC に合わせて設定
kinit administrator@EXAMPLE.LOCAL
klist

systemctl enable --now nfs-client.target rpc-gssd

mount -t nfs -o vers=4.1,sec=krb5p 192.168.20.28:/secure /data/secure''',
           caption='リスト20-5　Kerberos NFS のクライアント設定')

    b.code('''# ONTAP 側（概要）
vserver nfs kerberos realm create -vserver svm_nfs01 -realm EXAMPLE.LOCAL \\
  -kdc-vendor Microsoft -kdc-ip 192.168.10.11 -kdc-port 88 \\
  -adserver-name dc01 -adserver-ip 192.168.10.11

vserver nfs kerberos interface enable -vserver svm_nfs01 \\
  -lif lif_nfs01_n1_01 -spn nfs/svm-nfs01.example.local@EXAMPLE.LOCAL

# エクスポートルールを krb5p に変更
vserver export-policy rule modify -vserver svm_nfs01 -policyname ep_secure \\
  -ruleindex 1 -rorule krb5p -rwrule krb5p -superuser krb5p''',
           caption='リスト20-6　Kerberos NFS の ONTAP 側設定')

    b.table(
        ['sec の値', '保護範囲'],
        [
            ['sys', '認証なし（UID/GID をそのまま信頼）'],
            ['krb5', 'Kerberos による認証のみ'],
            ['krb5i', '認証 ＋ 完全性検証（改ざん検知）'],
            ['krb5p', '認証 ＋ 完全性検証 ＋ 通信の暗号化'],
        ],
        widths=[16, 84], caption='表20-3　NFS のセキュリティ方式')

    b.h2('NFS のトラブルシューティング')
    b.table(
        ['症状', '確認すべき点', '主な原因'],
        [
            ['mount がタイムアウト',
             'ping、network interface show、firewalld',
             'LIF ダウン、経路なし、VLAN 設定誤り'],
            ['access denied by server',
             'export-policy rule show、clientmatch',
             'クライアント IP がルールに一致していない'],
            ['Permission denied（マウントは成功）',
             'ls -ln でファイルの UID/GID、-unix-permissions',
             'UID/GID の不一致、superuser 設定、'
             'セキュリティスタイルの誤り'],
            ['root で書き込めない',
             'export-policy rule の superuser',
             'root が anon（65534）にマップされている'],
            ['server not responding',
             'ネットワーク統計、ONTAP 側の CPU/ディスク負荷',
             'パケットロス、ストレージ過負荷'],
            ['書き込みが遅い',
             'nfsstat、nconnect の有無、MTU、rsize/wsize',
             'nconnect 未使用、MTU 不一致による断片化'],
        ],
        widths=[20, 34, 46], caption='表20-4　NFS のトラブルシューティング')

    b.code('''# クライアント側の統計
nfsstat -c
nfsstat -m
mountstats /data/appdata

# ONTAP 側の統計
statistics show-periodic -object volume -instance vol_appdata_001
vserver nfs connected-clients show -vserver svm_nfs01
statistics start -object nfsv4 -sample-id nfs1
statistics show -sample-id nfs1''',
           caption='リスト20-7　NFS の統計確認')

    # ================================================== 第21章
    b.h1('iSCSI 接続とマルチパス')

    b.h2('接続の流れ')
    b.numbers([
        'Linux 側で iscsi-initiator-utils を導入し、IQN を確認する。',
        'ONTAP 側で igroup にその IQN を登録し、LUN をマッピングする。',
        'Linux 側でターゲットを discovery し、ログインする。',
        'device-mapper-multipath を有効化し、パスを集約する。',
        'マルチパスデバイス上にファイルシステムを作成しマウントする。',
    ])

    b.h2('Linux 側：イニシエータの設定')
    b.code('''# パッケージの確認
rpm -qa | grep iscsi-initiator-utils

# イニシエータ名（IQN）の確認
cat /etc/iscsi/initiatorname.iscsi
# InitiatorName=iqn.1994-05.com.redhat:appsv01

# セッションタイムアウトの設定（ONTAP 推奨値は 5）
vi /etc/iscsi/iscsid.conf
#   node.session.timeo.replacement_timeout = 5

systemctl enable iscsid
systemctl start iscsid
systemctl status iscsid''',
           caption='リスト21-1　iSCSI イニシエータの設定')

    b.note('replacement_timeout は、パスがタイムアウトしてから'
           'その上の I/O を失敗させるまでの待ち時間である。'
           'ONTAP 接続では 5 秒が推奨値。'
           '既定値（120 秒）のままだと、パス障害時に'
           '業務が 2 分間停止する。', kind='warn')

    b.h2('ターゲットの検出とログイン')
    b.code('''# ターゲット検出（ONTAP の iSCSI LIF の IP を指定）
iscsiadm --mode discovery --op update --type sendtargets --portal 192.168.20.28

# 出力例
# 192.168.20.28:3260,1063 iqn.1992-08.com.netapp:sn.xxxx:vs.15
# 192.168.20.29:3260,1061 iqn.1992-08.com.netapp:sn.xxxx:vs.15
# 192.168.21.28:3260,1057 iqn.1992-08.com.netapp:sn.xxxx:vs.15
# 192.168.21.29:3260,1059 iqn.1992-08.com.netapp:sn.xxxx:vs.15

# 全ターゲットへログイン
iscsiadm --mode node -l all

# 起動時の自動ログイン設定
iscsiadm --mode node -T iqn.1992-08.com.netapp:sn.xxxx:vs.15 \\
  -p 192.168.20.28:3260 -o update -n node.startup -v automatic

# セッション確認
iscsiadm --mode session''',
           caption='リスト21-2　ターゲットの検出とログイン')

    b.h2('マルチパスの設定')
    b.para('RHEL 8 以降では、空の /etc/multipath.conf を置くだけで'
           'OS に組み込まれた NetApp 向けの推奨パラメータが'
           '自動的に適用される。独自に値を書き換えないこと。')
    b.code('''# 空の multipath.conf を作成（無ければ）
touch /etc/multipath.conf

systemctl enable multipathd
systemctl start multipathd

multipath -ll''',
           caption='リスト21-3　マルチパスの有効化')

    b.table(
        ['パラメータ', '値'],
        [
            ['vendor', 'NETAPP'],
            ['product', 'LUN'],
            ['path_grouping_policy', 'group_by_prio'],
            ['path_selector', 'service-time 0'],
            ['path_checker', 'tur'],
            ['prio', 'ontap'],
            ['detect_prio', 'yes'],
            ['failback', 'immediate'],
            ['features', '2 pg_init_retries 50'],
            ['hardware_handler', '0'],
            ['retain_attached_hw_handler', 'yes'],
            ['no_path_retry', 'queue'],
            ['dev_loss_tmo', 'infinity'],
            ['fast_io_fail_tmo', '5'],
            ['flush_on_last_del', 'yes'],
            ['polling_interval', '5'],
            ['rr_weight', 'uniform'],
            ['user_friendly_names', 'no'],
        ],
        widths=[42, 58],
        caption='表21-1　ONTAP LUN 向けの OS 組み込みマルチパスパラメータ')

    b.note('これらの値は OS にコンパイル済みで、'
           '起動のたびに自動的に読み込まれる。'
           '他社製ストレージが同居していて defaults セクションを'
           '書き換えている場合のみ、NETAPP/LUN 専用の'
           'device スタンザを追加して上書きを打ち消す。')

    b.code('''# 他社ストレージ併用時に既定値が上書きされている場合の修正例
cat >> /etc/multipath.conf <<'EOF'
devices {
   device {
      vendor          "NETAPP"
      product         "LUN"
      no_path_retry   queue
      path_checker    tur
   }
}
EOF
systemctl reload multipathd
multipath -ll''',
           caption='リスト21-4　他社ストレージ併用時のパラメータ補正')

    b.h2('パス状態の読み方')
    b.code('''# AFF / FAS の場合（ALUA：最適パスと非最適パスの 2 グループ）
# multipath -ll
3600a0980383149764b5d567257516273 dm-0 NETAPP,LUN C-Mode
size=150G features='3 queue_if_no_path pg_init_retries 50' hwhandler='1 alua' wp=rw
|-+- policy='service-time 0' prio=50 status=active
| |- 16:0:3:0  sdcg 69:64  active ready running
| `- 10:0:0:0  sdb  8:16   active ready running
`-+- policy='service-time 0' prio=10 status=enabled
  |- 10:0:1:0  sdc  8:32   active ready running
  `- 16:0:2:0  sdcf 69:48  active ready running''',
           caption='リスト21-5　AFF/FAS のマルチパス出力')

    b.code('''# ASA の場合（全パスが最適・単一グループ）
# multipath -ll
3600a098038314e535a24584e4b496252 dm-32 NETAPP,LUN C-Mode
size=10G features='3 queue_if_no_path pg_init_retries 50' hwhandler='1 alua' wp=rw
`-+- policy='service-time 0' prio=50 status=active
  |- 11:0:0:41 sdan 66:112  active ready running
  |- 11:0:1:41 sdcb 68:240  active ready running
  |- 14:0:2:41 sdfd 129:240 active ready running
  `- 14:0:0:41 sddp 71:112  active ready running''',
           caption='リスト21-6　ASA のマルチパス出力')

    b.table(
        ['項目', '読み方'],
        [
            ['prio=50 / status=active',
             'アクティブ最適パス。LUN を所有するノードが提供する'],
            ['prio=10 / status=enabled',
             'アクティブ非最適パス。相手ノード経由。'
             '最適パスが無い場合のみ使用される'],
            ['active ready running', '正常なパス'],
            ['failed faulty running', '障害パス。要調査'],
            ['パス本数', 'AFF/FAS/ASA いずれも 1 LUN あたり 4 本を超えない設計とする。'
                         '4 本を超えると、ストレージ障害時に問題が起きうる'],
        ],
        widths=[28, 72], caption='表21-2　マルチパス出力の読み方')

    b.h2('ファイルシステムの作成とマウント')
    b.code('''# マルチパスデバイスの WWID 確認
multipath -ll
ls -l /dev/mapper/

# パーティションを作らず、デバイス全体に直接 FS を作る（推奨）
mkfs.xfs /dev/mapper/3600a0980383149764b5d567257516273

# UUID を取得
blkid /dev/mapper/3600a0980383149764b5d567257516273

mkdir -p /data/db
cat >> /etc/fstab <<'EOF'
UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  /data/db  xfs  defaults,_netdev,noatime  0 0
EOF

mount -a
findmnt /data/db
df -hT /data/db''',
           caption='リスト21-7　ファイルシステムの作成とマウント')

    b.note('SAN の LUN を fstab に書くときは _netdev が必須である。'
           'これを忘れると、ネットワークと iSCSI セッションが'
           '確立する前にマウントを試みて起動が失敗する。', kind='warn')

    b.h2('キュー深度の設定')
    b.para('キュー深度は、1 つのパスがストレージへ同時に'
           '投げられる I/O の数である。'
           'ホスト全体の合計がターゲットポートの上限を超えると、'
           'ストレージ側で QFULL が発生し性能が劣化する。')
    b.code('''# 現在値の確認
cat /sys/module/scsi_mod/parameters/*queue_depth 2>/dev/null
find /sys/class/scsi_device/*/device/queue_depth -exec sh -c \\
  'echo -n "$1: "; cat "$1"' _ {} \\;

# udev で恒久設定する例（NETAPP LUN のみ 32 に設定）
cat > /etc/udev/rules.d/62-netapp-queue-depth.rules <<'EOF'
ACTION=="add|change", SUBSYSTEM=="scsi", ATTR{vendor}=="NETAPP*", \\
  ATTR{model}=="LUN*", ATTR{queue_depth}="32"
EOF
udevadm control --reload
udevadm trigger --subsystem-match=scsi''',
           caption='リスト21-8　キュー深度の設定')

    b.note('キュー深度は「ホスト台数 × HBA ポート数 × LUN 数 × キュー深度」が'
           'ターゲットポートのキュー上限を超えないよう逆算して決める。'
           '値はプラットフォームによって異なるため、'
           'NetApp の SAN 構成ドキュメントの算出手順に従うこと。')

    b.h2('iSCSI のトラブルシューティング')
    b.table(
        ['症状', '確認すべき点', '主な原因'],
        [
            ['discovery で何も返らない',
             'ping、iSCSI LIF の状態、firewalld、3260/tcp',
             'LIF ダウン、経路誤り、VLAN 不一致'],
            ['ログインは成功するが LUN が見えない',
             'lun mapping show、igroup の IQN',
             'igroup への IQN 登録漏れ、マッピング漏れ'],
            ['パスが 2 本しか見えない',
             'iscsiadm --mode session、LIF の数',
             '片側サブネットのみ discovery している'],
            ['パスが 8 本以上見える',
             'LIF の設計、discovery した portal の数',
             'LIF が多すぎる。4 本以内に設計を見直す'],
            ['I/O が固まる',
             'replacement_timeout、no_path_retry',
             'タイムアウト値が既定のまま'],
            ['再起動後にマウントされない',
             'fstab の _netdev、node.startup',
             '_netdev 漏れ、自動ログイン未設定'],
        ],
        widths=[22, 34, 44], caption='表21-3　iSCSI のトラブルシューティング')

    # ================================================== 第22章
    b.h1('NVMe/TCP 接続')

    b.h2('NVMe-oF の特徴')
    b.bullets([
        'SCSI のプロトコルオーバーヘッドが無く、レイテンシが低い。',
        'マルチパスは dm-multipath ではなく'
        'カーネルのネイティブ NVMe マルチパスが担う。'
        'device-mapper-multipath の設定は不要かつ不適切。',
        'Linux Host Utilities は NVMe/FC・NVMe/TCP をサポートしない。'
        'nvme-cli と libnvme を使用する。',
        'NVMe/TCP は自動接続（auto-connect）に対応しないため、'
        'discovery と connect を明示的に行う。',
    ])

    b.h2('Linux 側の準備')
    b.code('''# 版数確認
uname -r
rpm -qa | grep nvme-cli       # 例: nvme-cli-2.16-2.el10.x86_64
rpm -qa | grep libnvme        # 例: libnvme-1.16.1-3.el10_2.x86_64

# ホスト NQN の確認
cat /etc/nvme/hostnqn
# nqn.2014-08.org.nvmexpress:uuid:4c4c4544-0056-5410-8048-c7c04f425633''',
           caption='リスト22-1　NVMe クライアントの準備')

    b.code('''# ONTAP 側：ホスト NQN がサブシステムに登録されているか確認
vserver nvme subsystem host show -vserver svm_san01

# 一致しない場合はホスト側の値に合わせて登録し直す
vserver nvme subsystem host add -vserver svm_san01 \\
  -subsystem nvme_appsv01 -host-nqn <ホストの hostnqn>''',
           caption='リスト22-2　ホスト NQN の登録確認')

    b.h2('検出と接続')
    b.code('''# discovery（-w はホスト側の送信元 IP、-a はターゲット IP）
nvme discover -t tcp -w 192.168.20.31 -a 192.168.20.28

# 出力例（抜粋）
# trtype:  tcp
# adrfam:  ipv4
# subtype: nvme subsystem
# portid:  9
# trsvcid: 4420
# subnqn:  nqn.1992-08.com.netapp:sn.xxxx:subsystem.nvme_appsv01
# traddr:  192.168.20.28
# sectype: none

# サブシステムへ一括接続（サブネットごとに実施）
nvme connect-all -t tcp -w 192.168.20.31 -a 192.168.20.28
nvme connect-all -t tcp -w 192.168.21.31 -a 192.168.21.28

# 確認
nvme list
nvme list-subsys''',
           caption='リスト22-3　NVMe/TCP の検出と接続')

    b.note('discovery のポートは 8009、I/O 接続のポートは 4420 である。'
           'ファイアウォールやスイッチ ACL で'
           '両方を許可する必要がある。')

    b.h2('マルチパスと iopolicy')
    b.code('''# サブシステムのモデルと iopolicy を確認
cat /sys/class/nvme-subsystem/nvme-subsys*/model
cat /sys/class/nvme-subsystem/nvme-subsys*/iopolicy

# model は "NetApp ONTAP Controller" であること
# iopolicy は queue-depth が推奨（RHEL 10.1 以降は既定）''',
           caption='リスト22-4　NVMe マルチパスの確認')

    b.para('RHEL 10.0 では既定が round-robin であるため、'
           'queue-depth に変更する場合は udev ルールを編集する。')
    b.code('''vi /usr/lib/udev/rules.d/71-nvmf-netapp.rules

# 変更前
ACTION=="add", SUBSYSTEM=="nvme-subsystem", ATTR{subsystype}=="nvm", \\
  ATTR{model}=="NetApp ONTAP Controller", ATTR{iopolicy}="round-robin"

# 変更後
ACTION=="add", SUBSYSTEM=="nvme-subsystem", ATTR{subsystype}=="nvm", \\
  ATTR{model}=="NetApp ONTAP Controller", ATTR{iopolicy}="queue-depth"

udevadm control --reload
udevadm trigger --subsystem-match=nvme-subsystem

cat /sys/class/nvme-subsystem/nvme-subsys0/iopolicy''',
           caption='リスト22-5　iopolicy の変更')

    b.note('iopolicy の変更は再起動不要で、'
           '該当するデバイスへ自動的に適用される。')

    b.h2('ファイルシステムの作成')
    b.code('''# ネームスペースの確認
nvme list
# /dev/nvme0n1 などが見える

# マルチパスデバイスの確認
nvme list-subsys /dev/nvme0n1

mkfs.xfs /dev/nvme0n1
blkid /dev/nvme0n1

mkdir -p /data/fast
cat >> /etc/fstab <<'EOF'
UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  /data/fast  xfs  defaults,_netdev,noatime  0 0
EOF
mount -a''',
           caption='リスト22-6　NVMe ネームスペース上の FS 作成')

    b.h2('起動時の自動接続')
    b.code('''# 複数サブシステムがある場合は config.json を使う
cat /etc/nvme/config.json

nvme connect-all -J /etc/nvme/config.json

# systemd による起動時接続
systemctl enable nvmf-autoconnect.service
systemctl enable nvmefc-boot-connections.service 2>/dev/null
systemctl status nvmf-autoconnect''',
           caption='リスト22-7　起動時の自動接続設定')

    b.note('「nvme disconnect-all」は、SAN ブート環境では'
           'ルートファイルシステムも切断してしまい'
           'システムが不安定になる。'
           'NVMe/TCP または NVMe/FC からブートしている'
           'システムでは実行しないこと。', kind='warn')

    b.h2('セキュア認証（DH-HMAC-CHAP）')
    b.para('ONTAP はインバンドのセキュア認証に対応する。'
           '非信頼ネットワークを経由する場合に使用する。')
    b.code('''nvme connect -t tcp -w <host-traddr> -a <tr-addr> -n <host_nqn> \\
  -S <authentication_host_secret> -C <authentication_controller_secret>

# 設定確認
nvme list-subsys''',
           caption='リスト22-8　セキュア認証付き接続')

    # ================================================== 第23章
    b.h1('SMB と S3 の接続（概要）')

    b.h2('Linux からの SMB 接続')
    b.code('''dnf -y install cifs-utils

# 認証情報ファイル（パーミッションを 600 にする）
cat > /etc/samba/cred_svm01 <<'EOF'
username=svc_backup
password=
domain=EXAMPLE
EOF
chmod 600 /etc/samba/cred_svm01

mkdir -p /mnt/smb01
mount -t cifs //svm-smb01.example.local/share01 /mnt/smb01 \\
  -o credentials=/etc/samba/cred_svm01,vers=3.1.1,uid=1000,gid=1000,_netdev

cat >> /etc/fstab <<'EOF'
//svm-smb01.example.local/share01  /mnt/smb01  cifs  credentials=/etc/samba/cred_svm01,vers=3.1.1,uid=1000,gid=1000,_netdev  0 0
EOF''',
           caption='リスト23-1　Linux から ONTAP SMB 共有へのマウント')

    b.note('Linux から SMB をマウントするのは、'
           'Windows 向け共有を一時的に参照する場合に限るべきである。'
           '業務データの恒常的なアクセスは NFS を使う。'
           'SMB は UID/GID のマッピングが複雑で、'
           'パーミッション設計の誤りが起きやすい。')

    b.h2('ONTAP S3 の利用')
    b.code('''# ONTAP 側：S3 サーバーの作成
vserver object-store-server create -vserver svm_s3 \\
  -object-store-server s3.example.local -is-http-enabled false \\
  -is-https-enabled true -secure-listener-port 443

# バケットの作成
vserver object-store-server bucket create -vserver svm_s3 \\
  -bucket bkt-backup -size 10TB -comment "backup target"

# ユーザーとアクセスキーの作成
vserver object-store-server user create -vserver svm_s3 -user s3user01
vserver object-store-server user show -vserver svm_s3 -fields access-key''',
           caption='リスト23-2　ONTAP S3 の設定')

    b.code('''# Linux 側から aws-cli で接続
dnf -y install awscli2
aws configure --profile ontap
# Access Key / Secret Key を入力

aws --profile ontap --endpoint-url https://s3.example.local \\
  s3 ls s3://bkt-backup/

aws --profile ontap --endpoint-url https://s3.example.local \\
  s3 cp ./backup.tar.gz s3://bkt-backup/''',
           caption='リスト23-3　Linux から ONTAP S3 へのアクセス')

    # ================================================== 第24章
    b.h1('接続検証と性能ベースライン取得')

    b.h2('機能検証')
    b.table(
        ['No', '検証項目', '手順', '合格基準'],
        [
            ['1', 'マウント／接続',
             'mount / multipath -ll / nvme list',
             '設計どおりのデバイスとパスが見える'],
            ['2', '読み書き',
             'dd で 1GB の書き込みと読み出し',
             'エラーなく完了'],
            ['3', 'パーミッション',
             '一般ユーザーと root での作成・削除',
             '設計どおりの可否'],
            ['4', '再起動後の自動接続',
             'reboot 後に df / multipath -ll',
             '手動操作なしで復旧'],
            ['5', 'パス障害（片系）',
             'ストレージ側の LIF を down、またはスイッチポートを閉塞',
             'I/O 継続。multipath でパスが failed になる'],
            ['6', 'パス復旧',
             '閉塞を解除',
             '自動でパスが active に戻る'],
            ['7', 'ストレージテイクオーバー',
             'storage failover takeover を実行',
             'I/O 継続（瞬断は許容範囲内）'],
            ['8', 'ギブバック',
             'storage failover giveback を実行',
             'I/O 継続、LIF が home へ戻る'],
        ],
        widths=[5, 20, 40, 35], caption='表24-1　接続検証項目',
        align_center_cols=[0])

    b.code('''# 書き込み・読み出しの簡易確認
dd if=/dev/zero of=/data/db/testfile bs=1M count=1024 oflag=direct
sync
echo 3 > /proc/sys/vm/drop_caches
dd if=/data/db/testfile of=/dev/null bs=1M iflag=direct
rm -f /data/db/testfile''',
           caption='リスト24-1　簡易 I/O 確認')

    b.h2('パス障害試験')
    b.code('''# ONTAP 側：片方の LIF を down させる
network interface modify -vserver svm_san01 -lif lif_iscsi_n1_a -status-admin down

# Linux 側：I/O を流しながらパス状態を監視
# ターミナル 1
dd if=/dev/zero of=/data/db/iotest bs=1M count=100000 oflag=direct
# ターミナル 2
watch -n 1 'multipath -ll | grep -E "status|running|faulty"'

# 復旧
network interface modify -vserver svm_san01 -lif lif_iscsi_n1_a -status-admin up''',
           caption='リスト24-2　パス障害試験')

    b.note('パス障害試験は必ず本番稼働前に実施する。'
           'ここで I/O が止まる場合、replacement_timeout や'
           'no_path_retry の設定に問題がある。'
           '本番稼働後に初めて片系障害が起きて'
           '業務が止まる事態を避けるための工程である。')

    b.h2('性能ベースラインの取得')
    b.para('構築完了時に性能を測定して記録しておく。'
           '運用中に「遅くなった」という申告を受けたとき、'
           '比較対象がなければ判断できない。')
    b.code('''dnf -y install fio

# ランダム読み取り（4KB, QD32）
fio --name=randread --filename=/data/db/fiotest --size=10G \\
    --rw=randread --bs=4k --iodepth=32 --numjobs=4 --direct=1 \\
    --ioengine=libaio --runtime=120 --time_based --group_reporting

# ランダム書き込み（4KB, QD32）
fio --name=randwrite --filename=/data/db/fiotest --size=10G \\
    --rw=randwrite --bs=4k --iodepth=32 --numjobs=4 --direct=1 \\
    --ioengine=libaio --runtime=120 --time_based --group_reporting

# シーケンシャル読み取り（1MB）
fio --name=seqread --filename=/data/db/fiotest --size=10G \\
    --rw=read --bs=1m --iodepth=8 --numjobs=2 --direct=1 \\
    --ioengine=libaio --runtime=120 --time_based --group_reporting

rm -f /data/db/fiotest''',
           caption='リスト24-3　fio による性能測定')

    b.table(
        ['記録項目', '取得元'],
        [
            ['IOPS（ランダム読み／書き）', 'fio の出力'],
            ['スループット（シーケンシャル読み／書き）', 'fio の出力'],
            ['平均レイテンシ、99 パーセンタイルレイテンシ', 'fio の出力'],
            ['ONTAP 側のノード CPU 使用率', 'statistics show-periodic'],
            ['ONTAP 側のボリューム別レイテンシ',
             'statistics volume show / qos statistics volume latency show'],
            ['ネットワーク使用率', 'ホスト側 sar -n DEV、ONTAP 側 statistics'],
            ['測定時の構成（マウントオプション、キュー深度、'
             'nconnect 値、MTU）', '設定ファイル'],
        ],
        widths=[44, 56], caption='表24-2　ベースラインとして記録する項目')

    b.code('''# ONTAP 側の同時測定
statistics show-periodic -object system -interval 5 -iterations 24
statistics show-periodic -object volume -instance vol_lun_appsv01 \\
  -interval 5 -iterations 24
qos statistics volume latency show -vserver svm_san01 -iterations 10''',
           caption='リスト24-4　ONTAP 側の性能測定')

    b.note('fio の測定結果は、測定条件（ブロックサイズ、'
           'キュー深度、並列度、direct I/O の有無）を'
           '必ずセットで記録する。条件が違えば数値は'
           '何倍も変わるため、条件のない数値は'
           '比較対象として使えない。')
