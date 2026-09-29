# -*- coding: utf-8 -*-
"""第4部 運用編 続き（第31章〜第35章）"""


def build(b):
    # ================================================== 第31章
    b.h1('障害対応')

    b.h2('一次対応の共通手順')
    b.numbers([
        '事象の確認：いつ、何が、どの範囲で起きているか。'
        '業務影響の有無を最初に判定する。',
        '全体状態の把握：cluster show、system health alert show、'
        'storage failover show を実行し、'
        '全体が生きているのか局所障害なのかを見極める。',
        '影響の封じ込め：業務継続に必要な措置'
        '（LIF の移動、パスの切り替え、テイクオーバー）を判断する。',
        '証跡の採取：AutoSupport の送信、'
        'EMS ログ、ホスト側の sosreport を取得する。'
        '復旧作業で消える情報があるため、復旧前に採取する。',
        'サポートへの連絡：NetApp サポートへケースを起票し、'
        'AutoSupport のシーケンス番号を伝える。',
        '復旧作業：サポートの指示または手順書に従って実施する。',
        '事後確認と報告：健全性の再確認、'
        '再発防止策の検討、報告書の作成。',
    ])

    b.note('証跡の採取は復旧作業の前に行う。'
           '再起動やギブバックで揮発する情報があり、'
           '後から「原因不明」となる最大の要因が'
           '証跡採取の漏れである。')

    b.h2('ディスク障害と交換')
    b.code('''# 障害ディスクの特定
storage disk show -broken
storage disk show -fields disk,shelf,bay,owner,container-type,state
system health alert show

# 物理位置の特定（LED 点灯）
storage disk set-led -disk 1.0.12 -action on -time 5

# スペアの状況確認
storage aggregate show-spare-disks

# 再構築の進捗
storage aggregate show-status
storage disk show -fields disk,state,percent-reconstructed''',
           caption='リスト31-1　ディスク障害の確認')

    b.para('ディスク障害の対応手順は次のとおり。'
           'ONTAP はスペアディスクがあれば自動的に再構築を開始する。')
    b.numbers([
        'EMS またはアラートでディスク障害を検知する。',
        'AutoSupport が送信され、NetApp から'
        '交換ディスクが自動発送される（保守契約による）。',
        '再構築が自動的に開始されていることを確認する。',
        '交換ディスクが到着したら、LED で物理位置を特定する。',
        '障害ディスクを抜去し、交換ディスクを挿入する。',
        '新しいディスクがスペアとして認識されることを確認する。',
        'ディスクファームウェアが自動更新されることを確認する。',
    ])

    b.code('''# 交換後の確認
storage disk show -container-type spare
storage disk show -fields disk,firmware-revision
storage aggregate show-spare-disks
system health alert show      # アラートが消えていること

# 所有権の手動割当が必要な場合
storage disk assign -disk 1.0.12 -owner cluster1-01

# 不良ディスクの所有権解除（交換前に必要な場合）
storage disk removeowner -disk 1.0.12''',
           caption='リスト31-2　ディスク交換後の確認')

    b.note('スペアディスクが 0 本の状態でディスクが故障すると、'
           '再構築が始まらず、追加の故障で'
           'データ損失に至る。スペア不足の警告は'
           '最優先で対応すること。', kind='warn')

    b.h2('パス障害')
    b.table(
        ['症状', 'ホスト側の確認', 'ONTAP 側の確認', '主な原因'],
        [
            ['一部パスが faulty',
             'multipath -ll、journalctl',
             'network interface show、'
             'network port show -link down',
             'ケーブル断、スイッチポート障害、LIF ダウン'],
            ['全パス消失（I/O 停止）',
             'iscsiadm --mode session、nvme list-subsys',
             'vserver iscsi show、network interface show',
             'ストレージ側のサービス停止、'
             'ネットワーク全体障害'],
            ['パスが復旧しない',
             'iscsiadm でのログイン再試行',
             'LIF の status-admin',
             'セッションが残留している。'
             'iscsiadm --mode node -u → -l で再接続'],
        ],
        widths=[16, 26, 26, 32], caption='表31-1　パス障害の切り分け')

    b.code('''# iSCSI セッションの再接続
iscsiadm --mode node -T <target_iqn> -p <ip:port> -u
iscsiadm --mode node -T <target_iqn> -p <ip:port> -l

# マルチパスの再スキャン
rescan-scsi-bus.sh -a          # sg3_utils
multipath -r
multipath -ll

# NVMe の再接続
nvme disconnect -n <subnqn>
nvme connect-all -t tcp -w <host-ip> -a <target-ip>''',
           caption='リスト31-3　パス復旧の操作')

    b.h2('EMS イベントの調査')
    b.code('''# 直近のエラー
event log show -severity <=ERROR
event log show -time >-24h -severity <=ERROR

# 特定メッセージの詳細と対処方法
event catalog show -message-name <メッセージ名>
event log show -message-name <メッセージ名> -instance

# ノード別
event log show -node cluster1-01 -severity <=ERROR''',
           caption='リスト31-4　EMS イベントの調査')

    b.table(
        ['重大度', '意味', '対応'],
        [
            ['EMERGENCY', 'システムが使用不能', '即時対応'],
            ['ALERT', '即座の対応が必要', '即時対応'],
            ['ERROR', 'エラー発生', '当日中に調査'],
            ['NOTICE', '正常だが注意すべき状態', '定期点検で確認'],
            ['INFORMATIONAL', '情報', '記録のみ'],
            ['DEBUG', 'デバッグ情報', 'サポート指示時のみ'],
        ],
        widths=[20, 36, 44], caption='表31-2　EMS の重大度')

    b.h2('サポートケースの起票')
    b.table(
        ['項目', '準備する内容'],
        [
            ['シリアル番号',
             'system node show -fields node,serialnumber'],
            ['ONTAP バージョン', 'version'],
            ['AutoSupport のシーケンス番号',
             'system node autosupport history show'],
            ['事象の発生日時と内容', '時刻はタイムゾーンを明記する'],
            ['業務影響の有無と範囲', '停止／縮退／影響なしの別'],
            ['実施済みの対処', '再起動、切り替えなど'],
            ['ホスト側の情報',
             'sosreport（RHEL 系）、'
             'multipath -ll、iscsiadm の出力'],
        ],
        widths=[26, 74], caption='表31-3　サポートケース起票時の準備情報')

    b.code('''# 事象発生時の AutoSupport 手動送信
system node autosupport invoke -node * -type all \\
  -message "Case#12345678 - disk failure on shelf1 bay12"

# パフォーマンスアーカイブの送信（性能問題の場合）
system node autosupport invoke-performance-archive -node cluster1-01 \\
  -start-date "09/22/2026 09:00:00" -duration 4h

# 送信結果の確認
system node autosupport history show -node * -seq-num *''',
           caption='リスト31-5　サポート向け情報の送信')

    b.h2('よくある事象と初動')
    b.table(
        ['事象', '初動'],
        [
            ['ボリュームが容量不足で書き込み不可',
             'volume show で使用率確認 → '
             'Snapshot の削除または autosize による拡張 → '
             'ローカル階層の空き確認'],
            ['ローカル階層が容量不足',
             'volume move で他階層へ移動 → '
             '不要ボリュームの削除 → 増設計画'],
            ['NFS クライアントが応答しない',
             'ONTAP 側の LIF とボリューム状態確認 → '
             'ホスト側 dmesg で "server not responding" 確認 → '
             'ネットワーク経路の確認'],
            ['SnapMirror が失敗',
             'snapmirror show -fields status,unhealthy-reason → '
             'ピアリング状態 → '
             'クラスタ間 LIF の疎通 → snapmirror resume'],
            ['テイクオーバーが発生した',
             'storage failover show で原因確認 → '
             'EMS ログで直前のイベント確認 → '
             'AutoSupport 送信 → ギブバック可否の判断'],
            ['性能が急に低下した',
             '第28章の切り分け手順 → '
             '直近の変更作業を確認 → '
             'QoS とワークロードの競合を確認'],
        ],
        widths=[26, 74], caption='表31-4　よくある事象と初動')

    # ================================================== 第32章
    b.h1('セキュリティ運用')

    b.h2('アクセス制御（RBAC）')
    b.code('''# アカウント一覧と権限
security login show
security login role show
security login role show -role admin

# カスタムロールの作成（例：ボリューム操作のみ許可）
security login role create -role vol_operator -cmddirname "volume" \\
  -access all
security login role create -role vol_operator -cmddirname "volume delete" \\
  -access none

# SVM 管理者の委譲
security login create -vserver svm_nfs01 -user-or-group-name svmadmin01 \\
  -application ssh -authentication-method password -role vsadmin

# 最終ログインと失敗回数
security login show -fields user-or-group-name,role-name,is-locked
security audit log show''',
           caption='リスト32-1　RBAC の設定と確認')

    b.para('ONTAP 9.17.1 以降では JIT（Just In Time）権限昇格に対応する。'
           '通常は低権限で運用し、必要なときだけ'
           '時間を区切って上位ロールへ昇格させる運用ができる。')

    b.h2('多要素認証と SAML')
    b.code('''# SSH の多要素認証（公開鍵 ＋ パスワード）
security login create -user-or-group-name ops_tanaka -application ssh \\
  -authentication-method publickey -role admin \\
  -second-authentication-method password

# SAML 認証（ONTAP 9.17.1 以降は Microsoft Entra を IdP として利用可能）
security saml-sp create -idp-uri <IdP メタデータ URI> \\
  -sp-host <クラスタ管理 IP>
security saml-sp show''',
           caption='リスト32-2　多要素認証の設定')

    b.h2('Multi-Admin Verification（MAV）')
    b.para('MAV は、破壊的な操作に複数管理者の承認を必須にする機能である。'
           'ランサムウェア攻撃で管理者権限が奪われた場合でも、'
           'ボリューム削除や Snapshot 削除を単独では実行できなくなる。')
    b.code('''# 承認グループの作成
security multi-admin-verify approval-group create -name mav_group1 \\
  -approvers admin,ops_tanaka -email storage-admin@example.com

# 対象コマンドのルール作成
security multi-admin-verify rule create -operation "volume delete" \\
  -required-approvers 1 -approval-groups mav_group1
security multi-admin-verify rule create \\
  -operation "volume snapshot delete" -required-approvers 1 \\
  -approval-groups mav_group1

# 機能の有効化
security multi-admin-verify modify -approval-groups mav_group1 -enabled true

# 申請と承認
security multi-admin-verify request show
security multi-admin-verify request approve -index <番号>''',
           caption='リスト32-3　MAV の設定')

    b.note('MAV を有効にする前に、承認者が不在になった場合の'
           '運用を決めておくこと。承認者が全員'
           'アクセスできない状況になると、'
           '正当な保守作業もできなくなる。')

    b.h2('ランサムウェア対策（ARP / ARP-AI）')
    b.table(
        ['項目', '内容'],
        [
            ['機能', 'ボリュームの I/O パターンとエントロピーを分析し、'
                     'ランサムウェアによる暗号化の兆候を検知する'],
            ['ARP と ARP/AI',
             '従来の ARP は学習期間を経て通常パターンを把握する。'
             'ARP/AI は機械学習モデルによる検知で、学習期間が不要'],
            ['対応ボリューム',
             'FlexVol は従来から対応。'
             'FlexGroup は ONTAP 9.18.1 以降で ARP/AI に対応し、'
             'FlexVol と機能同等になった'],
            ['既定の有効化',
             'ONTAP 9.18.1 以降、新規クラスタおよび 9.18.1 への'
             'アップグレード後、AFF A/C シリーズ、ASA、ASA r2 の'
             '新規ボリュームで 12 時間の猶予期間後に自動有効化される。'
             '猶予期間中にオプトアウトできる'],
            ['ハイパーバイザー対応',
             'ONTAP 9.17.1P5 以降、Hyper-V、KVM、OpenStack に対応'],
            ['検知時の動作',
             '疑わしい活動を検知すると Snapshot を自動作成し、'
             'EMS でアラートを発報する'],
        ],
        widths=[18, 82], caption='表32-1　ARP / ARP-AI の概要')

    b.code('''# 状態の確認
security anti-ransomware volume show
security anti-ransomware volume show -vserver svm_nfs01

# ドライラン（学習）モードで開始
security anti-ransomware volume dry-run -volume vol_appdata_001 \\
  -vserver svm_nfs01

# 新規ボリューム作成時に指定
volume create -volume vol_new -vserver svm_nfs01 -aggregate aggr1_n1 \\
  -size 1TB -anti-ransomware-state dry-run -junction-path /new

# 学習からの自動有効化を止める場合
vserver modify svm_nfs01 -anti-ransomware-auto-switch-from-learning-to-enabled false

# 検知イベントの確認と対応
security anti-ransomware volume attack show
security anti-ransomware volume attack clear-suspect -volume vol_appdata_001 \\
  -vserver svm_nfs01''',
           caption='リスト32-4　ARP の操作')

    b.h2('改ざん防止 Snapshot')
    b.code('''# Snapshot ロック（SnapLock ライセンスが必要）
volume snapshot policy modify -vserver svm_nfs01 -policy sp_standard \\
  -enabled true
volume modify -vserver svm_nfs01 -volume vol_appdata_001 \\
  -snapshot-locking-enabled true

volume snapshot modify -vserver svm_nfs01 -volume vol_appdata_001 \\
  -snapshot daily.2026-09-22_0010 -expiry-time "09/22/2027 00:10:00"

volume snapshot show -fields snapshot,expiry-time,snaplock-expiry-time''',
           caption='リスト32-5　改ざん防止 Snapshot')

    b.h2('監査ログ')
    b.code('''# ONTAP の管理操作監査ログ
security audit log show
security audit log show -timestamp >-24h
security audit show                      # 監査対象の設定

# 監査対象の設定（set / get 両方を記録）
security audit modify -cliget on -ontapiget on -httpget on

# 外部ログサーバーへの転送
cluster log-forwarding create -destination syslog.example.local -port 514 \\
  -facility local3 -protocol udp-unencrypted
cluster log-forwarding show''',
           caption='リスト32-6　監査ログの設定')

    b.h2('暗号化')
    b.table(
        ['方式', '内容', '鍵管理'],
        [
            ['NVE（NetApp Volume Encryption）',
             'ボリューム単位のソフトウェア暗号化',
             'オンボード鍵マネージャ（OKM）または外部 KMIP'],
            ['NAE（NetApp Aggregate Encryption）',
             'ローカル階層単位の暗号化。重複排除の効率を保てる',
             '同上'],
            ['NSE（NetApp Storage Encryption）',
             '自己暗号化ドライブ（SED）による暗号化',
             '外部 KMIP または OKM'],
            ['IPsec', '通信経路の暗号化。'
                      'ONTAP 9.18.1 で IPv6 のハードウェアオフロードに対応',
             '事前共有鍵または証明書'],
        ],
        widths=[24, 46, 30], caption='表32-2　ONTAP の暗号化方式')

    b.code('''# オンボード鍵マネージャの設定
security key-manager onboard enable
security key-manager key query

# ボリューム暗号化の有効化
volume modify -vserver svm_nfs01 -volume vol_appdata_001 -encrypt true
volume encryption conversion show
volume show -fields encrypt,encryption-state''',
           caption='リスト32-7　ボリューム暗号化の設定')

    b.note('オンボード鍵マネージャのパスフレーズと'
           'バックアップ情報を紛失すると、'
           '暗号化されたデータは二度と復号できない。'
           'パスフレーズは組織の鍵管理手順に従って'
           '厳重に保管すること。', kind='warn')

    b.h2('セキュリティ点検項目')
    b.table(
        ['No', '点検項目', '頻度'],
        [
            ['1', '管理者アカウントの棚卸し（不要アカウントの削除）', '月次'],
            ['2', '公開鍵の棚卸し', '四半期'],
            ['3', 'ロール権限の妥当性確認', '半期'],
            ['4', '証明書の有効期限確認', '月次'],
            ['5', '監査ログのレビュー（想定外の操作の有無）', '月次'],
            ['6', '既知脆弱性の確認（NetApp セキュリティアドバイザリ）', '月次'],
            ['7', 'ARP の検知状況確認', '日次（自動監視）'],
            ['8', 'Telnet / RSH / HTTP が無効であることの確認', '四半期'],
            ['9', 'MAV ルールの妥当性確認', '半期'],
        ],
        widths=[5, 70, 25], caption='表32-3　セキュリティ点検項目',
        align_center_cols=[0])

    # ================================================== 第33章
    b.h1('運用の自動化')

    b.h2('自動化手段の整理')
    b.table(
        ['手段', '特徴', '向いている用途'],
        [
            ['ONTAP REST API',
             'ONTAP 9.6 以降で提供。'
             '現在の戦略的かつ推奨される自動化手段',
             '任意の言語からの統合、独自ツール開発'],
            ['Python クライアント\nライブラリ（netapp-ontap）',
             'REST API を抽象化した Python パッケージ。'
             '接続管理、非同期処理、例外処理を提供。'
             'PyPI から pip で導入',
             'スクリプトによる日常運用の自動化'],
            ['PowerShell Toolkit\n（NetApp.ONTAP）',
             '2,400 を超えるコマンドレット。'
             'PowerShell Gallery または NetApp サポートサイトから入手。'
             'コミュニティサポート',
             'Windows 管理者による運用、'
             '既存 PowerShell 資産との統合'],
            ['Ansible\n（netapp.ontap コレクション）',
             'NetApp 認定モジュール。宣言的に構成を記述',
             '構成管理、多数クラスタへの一括適用'],
            ['ONTAPI（ZAPI）',
             '旧来の独自 API。'
             'REST への移行が推奨されている',
             '既存資産の保守のみ。新規開発では使わない'],
        ],
        widths=[18, 46, 36], caption='表33-1　ONTAP の自動化手段')

    b.note('ONTAPI（ZAPI）は段階的に廃止へ向かっている。'
           '既存のスクリプトがある場合は、'
           'NetApp が提供する移行ガイドに従って'
           'REST API への移行を計画すること。')

    b.h2('REST API の基本')
    b.code('''# 最初の呼び出し（バージョン取得）
curl --request GET \\
  "https://cluster1-mgmt.example.local/api/cluster?fields=version" \\
  --user admin:password

# 主要なエンドポイント
# /api/cluster                      クラスタ情報
# /api/cluster/nodes                ノード
# /api/storage/aggregates           ローカル階層
# /api/storage/volumes              ボリューム
# /api/storage/luns                 LUN
# /api/svm/svms                     SVM
# /api/network/ip/interfaces        LIF
# /api/snapmirror/relationships     SnapMirror
# /api/support/ems/events           EMS イベント
# /api/support/autosupport          AutoSupport

# ボリューム一覧（必要な項目だけ取得）
curl -s --user admin:password \\
  "https://cluster1-mgmt.example.local/api/storage/volumes?fields=name,size,space.used,svm.name&max_records=100" \\
  | python3 -m json.tool''',
           caption='リスト33-1　REST API の基本操作')

    b.h2('Python クライアントライブラリ')
    b.code('''pip install netapp-ontap''', caption='リスト33-2　ライブラリの導入')

    b.code('''from netapp_ontap import config, HostConnection
from netapp_ontap.resources import Volume, Aggregate, Node

config.CONNECTION = HostConnection(
    "cluster1-mgmt.example.local",
    username="monitor01",
    password="",
    verify=True,          # 本番では証明書検証を有効にする
)

# ローカル階層の使用率一覧
for aggr in Aggregate.get_collection(fields="name,space.block_storage"):
    bs = aggr.space.block_storage
    used_pct = bs.used * 100 / bs.size
    print(f"{aggr.name:20s} {used_pct:5.1f}%  "
          f"used={bs.used/10244:.2f}TiB  size={bs.size/10244:.2f}TiB")

# 使用率 80% 超のボリュームを抽出
for vol in Volume.get_collection(fields="name,svm.name,space.size,space.used"):
    if not hasattr(vol, "space"):
        continue
    pct = vol.space.used * 100 / vol.space.size
    if pct > 80:
        print(f"[WARN] {vol.svm.name}/{vol.name}  {pct:.1f}%")''',
           caption='リスト33-3　Python による容量レポート')

    b.note('netapp-ontap パッケージのバージョンは'
           'ONTAP のバージョンに対応している'
           '（9.17.1、9.18.1、9.19.1 など）。'
           '接続先クラスタのバージョンに合わせた'
           'パッケージを使用すること。')

    b.h2('Ansible による構成管理')
    b.code('''ansible-galaxy collection install netapp.ontap
pip install netapp-lib requests''', caption='リスト33-4　Ansible の準備')

    b.code('''---
- name: ONTAP volume provisioning
  hosts: localhost
  gather_facts: false
  collections:
    - netapp.ontap

  vars:
    login: &login
      hostname: cluster1-mgmt.example.local
      username: admin
      password: "{{ ontap_password }}"
      https: true
      validate_certs: true
      use_rest: always

  tasks:
    - name: Create volume
      na_ontap_volume:
        state: present
        name: vol_ansible_001
        vserver: svm_nfs01
        aggregate_name: aggr1_n1
        size: 500
        size_unit: gb
        space_guarantee: none
        policy: ep_appsv
        junction_path: /ansible001
        snapshot_policy: sp_standard
        <<: *login

    - name: Set QoS adaptive policy
      na_ontap_volume:
        state: present
        name: vol_ansible_001
        vserver: svm_nfs01
        qos_adaptive_policy_group: apg_perf
        <<: *login''',
           caption='リスト33-5　Ansible プレイブックの例')

    b.h2('PowerShell Toolkit')
    b.code('''Install-Module -Name NetApp.ONTAP -Scope CurrentUser

$cred = Get-Credential
Connect-NcController -Name cluster1-mgmt.example.local -Credential $cred -HTTPS

# ボリューム一覧
Get-NcVol | Select-Object Name, Vserver,
    @{n='SizeGB';e={[math]::Round($_.TotalSize/1GB,1)}},
    @{n='UsedPct';e={[math]::Round($_.Used,1)}} |
    Sort-Object UsedPct -Descending | Format-Table -AutoSize

# ローカル階層
Get-NcAggr | Select-Object Name, State,
    @{n='UsedPct';e={$_.AggrSpace.PercentUsedCapacity}}

# SnapMirror 状態
Get-NcSnapmirror | Select-Object SourceLocation, DestinationLocation,
    Status, State, LagTime''',
           caption='リスト33-6　PowerShell Toolkit の利用例')

    b.h2('自動化の適用範囲')
    b.table(
        ['業務', '自動化の可否', '推奨手段'],
        [
            ['日次点検の情報収集', '全自動可',
             'Python / PowerShell によるレポート生成'],
            ['容量レポートの作成', '全自動可', 'REST API ＋ BI ツール'],
            ['ボリュームの払い出し', '全自動可（承認フローと組み合わせる）',
             'Ansible'],
            ['Snapshot の取得', '全自動（ONTAP のスケジュール機能）', 'ONTAP 標準'],
            ['性能の可視化', '全自動可', 'Harvest ＋ Prometheus ＋ Grafana'],
            ['アップグレード', '半自動（ANDU）', 'System Manager / CLI'],
            ['障害対応', '一次切り分けの情報収集のみ自動化',
             'スクリプトによる情報採取'],
            ['DR 切り替え', '自動化は推奨しない',
             '手順書に基づく人による判断と実行'],
        ],
        widths=[22, 38, 40], caption='表33-2　自動化の適用範囲')

    b.note('DR 切り替えの完全自動化は推奨しない。'
           '一時的なネットワーク分断で誤って'
           '切り替わる（スプリットブレイン）リスクがあり、'
           'その被害は手動切り替えの遅延よりも大きい。'
           '自動化するなら判断材料の提示までとし、'
           '実行は人が行う設計とする。')

    # ================================================== 第34章
    b.h1('パラメータシートとチェックリスト')

    b.h2('ONTAP クラスタ パラメータシート')
    b.table(
        ['区分', '項目', '設計値', '設定確認コマンド'],
        [
            ['クラスタ', 'クラスタ名', '　', 'cluster show'],
            ['クラスタ', 'ONTAP バージョン', '　', 'version'],
            ['クラスタ', 'ノード数', '　', 'cluster show'],
            ['クラスタ', 'クラスタ管理 LIF / IP', '　',
             'network interface show -role cluster-mgmt'],
            ['クラスタ', 'タイムゾーン', '　', 'cluster date show'],
            ['クラスタ', 'NTP サーバー', '　',
             'cluster time-service ntp server show'],
            ['クラスタ', 'DNS ドメイン / サーバー', '　',
             'vserver services name-service dns show'],
            ['ノード', 'ノード名', '　', 'system node show'],
            ['ノード', 'ノード管理 LIF / IP', '　', 'network interface show'],
            ['ノード', 'SP / BMC の IP', '　',
             'system service-processor show'],
            ['ネットワーク', 'ifgrp 構成', '　', 'network port ifgrp show'],
            ['ネットワーク', 'VLAN', '　', 'network port vlan show'],
            ['ネットワーク', 'ブロードキャストドメイン / MTU', '　',
             'network port broadcast-domain show'],
            ['ネットワーク', 'サブネット', '　', 'network subnet show'],
            ['ストレージ', 'ローカル階層名 / RAID タイプ / サイズ', '　',
             'storage aggregate show'],
            ['ストレージ', 'ホットスペア本数', '　',
             'storage aggregate show-spare-disks'],
            ['SVM', 'SVM 名 / ルートボリューム', '　', 'vserver show'],
            ['SVM', '有効プロトコル', '　',
             'vserver show -fields allowed-protocols'],
            ['SVM', 'エクスポートポリシー', '　',
             'vserver export-policy rule show'],
            ['ボリューム', 'ボリューム名 / サイズ / ジャンクションパス', '　',
             'volume show'],
            ['ボリューム', 'Snapshot ポリシー', '　',
             'volume show -fields snapshot-policy'],
            ['ボリューム', 'QoS ポリシー', '　',
             'volume show -fields qos-policy-group'],
            ['SAN', 'LUN パス / サイズ / ostype', '　', 'lun show'],
            ['SAN', 'igroup / イニシエータ', '　', 'lun igroup show'],
            ['SAN', 'NVMe サブシステム / ホスト NQN', '　',
             'vserver nvme subsystem show'],
            ['保護', 'SnapMirror 関係 / ポリシー / スケジュール', '　',
             'snapmirror show'],
            ['運用', 'AutoSupport 送信方式 / 宛先', '　',
             'system node autosupport show'],
            ['運用', 'EMS 通知先', '　', 'event notification show'],
            ['セキュリティ', '管理者アカウント / ロール', '　',
             'security login show'],
            ['セキュリティ', 'ARP の状態', '　',
             'security anti-ransomware volume show'],
            ['セキュリティ', '暗号化の有無', '　',
             'volume show -fields encrypt'],
        ],
        widths=[10, 34, 14, 42], caption='表34-1　ONTAP パラメータシート')

    b.h2('Linux ホスト パラメータシート')
    b.table(
        ['区分', '項目', '設計値', '確認コマンド'],
        [
            ['OS', 'ディストリビューション / 版数', '　', 'cat /etc/os-release'],
            ['OS', 'カーネル版数', '　', 'uname -r'],
            ['ネットワーク', 'ホスト名', '　', 'hostnamectl'],
            ['ネットワーク', '管理 IP / ボンディング', '　',
             'ip -br addr / cat /proc/net/bonding/bond0'],
            ['ネットワーク', 'ストレージ IP（2 系統）', '　', 'ip -br addr'],
            ['ネットワーク', 'MTU', '　', 'ip link show'],
            ['ストレージ', 'NFS マウントとオプション', '　',
             'findmnt -t nfs,nfs4'],
            ['ストレージ', 'iSCSI IQN', '　',
             'cat /etc/iscsi/initiatorname.iscsi'],
            ['ストレージ', 'replacement_timeout', '　',
             'grep replacement_timeout /etc/iscsi/iscsid.conf'],
            ['ストレージ', 'マルチパス WWID / パス数', '　', 'multipath -ll'],
            ['ストレージ', 'キュー深度', '　',
             'cat /sys/class/scsi_device/*/device/queue_depth'],
            ['ストレージ', 'ホスト NQN', '　', 'cat /etc/nvme/hostnqn'],
            ['ストレージ', 'NVMe iopolicy', '　',
             'cat /sys/class/nvme-subsystem/*/iopolicy'],
            ['ストレージ', 'ファイルシステムとマウント', '　', 'findmnt / df -hT'],
            ['セキュリティ', 'SELinux モード', '　', 'getenforce'],
            ['セキュリティ', 'firewalld の許可内容', '　',
             'firewall-cmd --list-all-zones'],
            ['運用', 'tuned プロファイル', '　', 'tuned-adm active'],
            ['運用', 'ログ転送先', '　', 'cat /etc/rsyslog.d/90-forward.conf'],
        ],
        widths=[10, 32, 14, 44], caption='表34-2　Linux ホスト パラメータシート')

    b.h2('構築完了チェックリスト（ONTAP）')
    b.table(
        ['No', '確認項目', '合格基準'],
        [
            ['1', 'cluster show', '全ノード Health=true / Eligibility=true'],
            ['2', 'cluster ring show', '全リング master/secondary が揃う'],
            ['3', 'storage failover show', 'Takeover Possible=true'],
            ['4', 'system health status show', 'ok'],
            ['5', 'system health alert show', '0 件'],
            ['6', 'network interface show', '全 LIF up / is-home=true'],
            ['7', 'network port reachability show', '全ポート ok'],
            ['8', 'storage aggregate show', '設計どおりの階層とサイズ'],
            ['9', 'storage aggregate show-spare-disks', '設計本数以上'],
            ['10', 'vserver show', '設計どおりの SVM'],
            ['11', 'volume show', '設計どおりのボリューム'],
            ['12', 'lun show / nvme namespace show', '設計どおり'],
            ['13', 'system license show', '必要ライセンスがすべて有効'],
            ['14', 'cluster time-service ntp server show', 'NTP 同期済'],
            ['15', 'system node autosupport check show', '全項目 ok'],
            ['16', 'AutoSupport テスト送信', 'Sent Successful'],
            ['17', 'event notification show', '通知先が設定済'],
            ['18', 'security login show', '個人アカウントが作成済'],
            ['19', 'security certificate show', 'CA 署名証明書が導入済'],
            ['20', 'system configuration backup settings show',
             '外部保存先が設定済'],
            ['21', 'Active IQ Config Advisor', '重大な指摘が 0 件'],
            ['22', 'テイクオーバー／ギブバック試験', '成功、I/O 継続'],
        ],
        widths=[5, 45, 50], caption='表34-3　ONTAP 構築完了チェックリスト',
        align_center_cols=[0])

    b.h2('接続完了チェックリスト')
    b.table(
        ['No', '確認項目', '合格基準'],
        [
            ['1', 'マウント／デバイス認識', '設計どおりのデバイスが見える'],
            ['2', 'パス数', '設計値と一致（4 本以内）'],
            ['3', 'マルチパスパラメータ', '表21-1 の値'],
            ['4', '読み書き', 'エラーなく完了'],
            ['5', 'パーミッション', '設計どおりの可否'],
            ['6', '再起動後の自動接続', '手動操作なしで復旧'],
            ['7', 'パス障害試験', 'I/O 継続'],
            ['8', 'パス復旧', '自動で active に復帰'],
            ['9', 'テイクオーバー時の I/O', '継続（瞬断が許容範囲内）'],
            ['10', '性能ベースライン', 'fio 測定結果を記録済'],
        ],
        widths=[5, 40, 55], caption='表34-4　接続完了チェックリスト',
        align_center_cols=[0])

    b.h2('運用移行チェックリスト')
    b.table(
        ['No', '確認項目', '合格基準'],
        [
            ['1', '監視設定', 'EMS 通知、ホスト監視が稼働'],
            ['2', '通知の到達確認', 'テストアラートが担当者へ届く'],
            ['3', 'データ保護設定', 'Snapshot ポリシー、SnapMirror が稼働'],
            ['4', 'リストア試験', 'ファイル単位の復旧に成功'],
            ['5', '構成バックアップ', '外部保存先に取得済'],
            ['6', '運用手順書の引き渡し', '日次・週次・月次手順が整備済'],
            ['7', '連絡体制', 'サポート窓口、エスカレーション先が明確'],
            ['8', 'パラメータシート', '実機の値で記入済'],
            ['9', 'エビデンス', '全チェック項目の出力を保管済'],
        ],
        widths=[5, 40, 55], caption='表34-5　運用移行チェックリスト',
        align_center_cols=[0])

    # ================================================== 第35章
    b.h1('出典一覧')

    b.para('本書の記述は、次の一次情報を参照して作成した。'
           '（参照日：2026年9月22日）')

    b.h2('NetApp 公式ドキュメント')
    b.table(
        ['No', '資料名', 'URL'],
        [
            ['1', 'ONTAP 9 ドキュメント（総覧）',
             'https://docs.netapp.com/us-en/ontap/'],
            ['2', 'ONTAP 9 リリースサポート（リリース日・サポートレベル）',
             'https://docs.netapp.com/us-en/ontap/release-notes/'
             'release-support-reference.html'],
            ['3', 'What\'s new in ONTAP 9.19.1',
             'https://docs.netapp.com/us-en/ontap/release-notes/'
             'whats-new-9191.html'],
            ['4', 'What\'s new in ONTAP 9.18.1',
             'https://docs.netapp.com/us-en/ontap/release-notes/'
             'whats-new-9181.html'],
            ['5', 'What\'s new in ONTAP 9.17.1',
             'https://docs.netapp.com/us-en/ontap/release-notes/'
             'whats-new-9171.html'],
            ['6', 'ONTAP クラスタセットアップ ワークフロー',
             'https://docs.netapp.com/us-en/ontap/software_setup/'
             'workflow-summary.html'],
            ['7', 'クラスタセットアップ情報の収集（ワークシート）',
             'https://docs.netapp.com/us-en/ontap/software_setup/'
             'gather_cluster_setup_information.html'],
            ['8', 'ONTAP クラスタの作成とノードの join',
             'https://docs.netapp.com/us-en/ontap/software_setup/'
             'setup-cluster.html'],
            ['9', 'ローカル階層（aggregate）の管理コマンド',
             'https://docs.netapp.com/us-en/ontap/disks-aggregates/'
             'commands-manage-aggregates-reference.html'],
            ['10', 'システムヘルス監視コマンド',
             'https://docs.netapp.com/us-en/ontap/system-admin/'
             'commands-monitor-health-system-reference.html'],
            ['11', 'AutoSupport の管理コマンド',
             'https://docs.netapp.com/us-en/ontap/system-admin/'
             'commands-manage-autosupport-reference.html'],
            ['12', '手動テイクオーバー',
             'https://docs.netapp.com/us-en/ontap/high-availability/'
             'ha_manual_takeover.html'],
            ['13', '手動ギブバック',
             'https://docs.netapp.com/us-en/ontap/high-availability/'
             'ha_manual_giveback.html'],
            ['14', 'ONTAP のアップグレード',
             'https://docs.netapp.com/us-en/ontap/upgrade/'],
            ['15', 'Autonomous Ransomware Protection',
             'https://docs.netapp.com/us-en/ontap/anti-ransomware/'],
            ['16', 'QoS スループット上限の設定',
             'https://docs.netapp.com/us-en/ontap/performance-admin/'
             'set-throughput-ceiling-qos-task.html'],
            ['17', 'ONTAP SAN ホスト構成（総覧）',
             'https://docs.netapp.com/us-en/ontap-sanhost/'],
            ['18', 'RHEL 10.x の FCP / iSCSI 構成',
             'https://docs.netapp.com/us-en/ontap-sanhost/hu-rhel-10x.html'],
            ['19', 'RHEL 10.x の NVMe-oF 構成',
             'https://docs.netapp.com/us-en/ontap-sanhost/'
             'nvme-rhel-10x.html'],
            ['20', 'Linux Host Utilities 8.0 のインストール',
             'https://docs.netapp.com/us-en/ontap-sanhost/hu-luhu-80.html'],
            ['21', 'ONTAP 自動化（REST API）',
             'https://docs.netapp.com/us-en/ontap-automation/'],
            ['22', 'ONTAP Python クライアントライブラリ',
             'https://docs.netapp.com/us-en/ontap-automation/python/'
             'learn-about-pcl.html'],
            ['23', 'NetApp ONTAP PowerShell Toolkit',
             'https://docs.netapp.com/us-en/ontap-automation/pstk/'
             'learn-about-pstk.html'],
            ['24', 'ONTAP Select の概要',
             'https://docs.netapp.com/us-en/ontap-select/'
             'concept_ots_overview.html'],
            ['25', 'ONTAP Select のハイパーバイザー／ハードウェア要件',
             'https://docs.netapp.com/us-en/ontap-select/'
             'reference_plan_ots_hardware.html'],
            ['26', 'NetApp Interoperability Matrix Tool（IMT）',
             'https://imt.netapp.com/matrix/'],
            ['27', 'NetApp Hardware Universe',
             'https://hwu.netapp.com/'],
            ['28', 'NetApp サポートサイト',
             'https://mysupport.netapp.com/'],
            ['29', 'NetApp Harvest（OSS）',
             'https://github.com/NetApp/harvest'],
            ['30', 'NetApp Ansible コレクション（netapp.ontap）',
             'https://galaxy.ansible.com/ui/repo/published/netapp/ontap/'],
        ],
        widths=[5, 34, 61], caption='表35-1　NetApp 公式ドキュメント',
        align_center_cols=[0], font_size=8)

    b.h2('Linux ディストリビューション関連')
    b.table(
        ['No', '資料名', 'URL'],
        [
            ['31', 'Red Hat Enterprise Linux ライフサイクル',
             'https://access.redhat.com/support/policy/updates/errata'],
            ['32', 'Red Hat Enterprise Linux 10 リリースノート',
             'https://docs.redhat.com/en/documentation/'
             'red_hat_enterprise_linux/10/'],
            ['33', 'RHEL 10 導入時の考慮事項',
             'https://docs.redhat.com/en/documentation/'
             'red_hat_enterprise_linux/10/html-single/'
             'considerations_in_adopting_rhel_10/index'],
            ['34', 'RHEL 10 のポスト量子暗号',
             'https://www.redhat.com/en/blog/'
             'post-quantum-cryptography-red-hat-enterprise-linux-10'],
            ['35', 'Rocky Linux',
             'https://rockylinux.org/'],
            ['36', 'AlmaLinux リリースノート',
             'https://wiki.almalinux.org/release-notes/'],
            ['37', 'Ubuntu 26.04 LTS リリースノート',
             'https://documentation.ubuntu.com/release-notes/26.04/'],
        ],
        widths=[5, 34, 61], caption='表35-2　Linux 関連資料',
        align_center_cols=[0], font_size=8)

    b.note('本書に記載したバージョン情報・サポート期限は'
           '2026年9月22日時点の公開情報に基づく。'
           '実際の構築にあたっては、必ず最新の'
           'IMT および公式ドキュメントで再確認すること。'
           '特にサポート期限とアップグレードパスは'
           '変更されることがある。')
