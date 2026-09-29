# -*- coding: utf-8 -*-
"""第4部 運用編（第25章〜第30章）"""


def build(b):
    # ================================================== 第25章
    b.h1('日常運用と定期点検')

    b.h2('点検の枠組み')
    b.para('運用は「異常を早く見つける」ことに尽きる。'
           '日次・週次・月次の点検項目を定め、'
           '結果を記録して傾向を追う。'
           '自動監視（第26章）で拾える項目は自動化し、'
           '人手の点検は傾向判断が必要なものに絞る。')

    b.h2('日次点検')
    b.table(
        ['No', '点検項目', 'コマンド', '正常判定'],
        [
            ['1', 'クラスタ健全性', 'cluster show',
             '全ノード Health=true、Eligibility=true'],
            ['2', 'システムヘルス', 'system health status show',
             'Status=ok'],
            ['3', 'サブシステム状態', 'system health subsystem show',
             '全サブシステム ok'],
            ['4', 'アラート', 'system health alert show', '0 件'],
            ['5', 'HA 状態', 'storage failover show',
             'Takeover Possible=true、State=connected'],
            ['6', 'EMS の重大イベント',
             'event log show -severity <=ERROR -time >-24h',
             '未対応の ERROR/ALERT なし'],
            ['7', 'ディスク障害', 'storage disk show -broken', '0 件'],
            ['8', 'スペアディスク', 'storage aggregate show-spare-disks',
             '設計本数以上'],
            ['9', 'ローカル階層容量',
             'storage aggregate show -fields percent-used',
             'しきい値未満'],
            ['10', 'ボリューム容量',
             'volume show -fields percent-used',
             'しきい値未満'],
            ['11', 'LIF の位置',
             'network interface show -fields is-home',
             'すべて true'],
            ['12', 'SnapMirror 状態',
             'snapmirror show -fields state,healthy,lag-time',
             'healthy=true、ラグが規定内'],
            ['13', 'AutoSupport 送信',
             'system node autosupport history show',
             '直近が Sent Successful'],
            ['14', 'ジョブの失敗', 'job show -state failure', '0 件'],
            ['15', 'Linux：失敗ユニット', 'systemctl --failed', '0 件'],
            ['16', 'Linux：FS 使用率', 'df -hT', 'しきい値未満'],
            ['17', 'Linux：マルチパス', 'multipath -ll',
             '全パス active ready running'],
            ['18', 'Linux：I/O エラー',
             'journalctl -p err -S "24 hours ago"', 'I/O 関連エラーなし'],
        ],
        widths=[5, 20, 42, 33], caption='表25-1　日次点検項目',
        align_center_cols=[0])

    b.code('''#!/bin/bash
# 日次点検スクリプトの例（ONTAP 側。SSH 鍵認証で実行）
CLUSTER=cluster1-mgmt
USER=monitor01
OUT=/var/log/ontap-daily-$(date +%Y%m%d).log

run() { echo "### $1" >> "$OUT"; ssh -o BatchMode=yes "$USER@$CLUSTER" "$1" >> "$OUT" 2>&1; }

: > "$OUT"
run "cluster show"
run "system health status show"
run "system health subsystem show"
run "system health alert show"
run "storage failover show"
run "storage disk show -broken"
run "storage aggregate show-spare-disks"
run "storage aggregate show -fields percent-used"
run "network interface show -fields is-home,curr-node,curr-port"
run "snapmirror show -fields state,healthy,lag-time"
run "system node autosupport history show -node * -seq-num *"
run "job show -state failure"
run "event log show -severity <=ERROR"''',
           caption='リスト25-1　日次点検スクリプトの例')

    b.h2('週次点検')
    b.table(
        ['No', '点検項目', 'コマンド／方法'],
        [
            ['1', '容量の増加傾向', 'ローカル階層とボリュームの使用率を前週と比較'],
            ['2', '性能の傾向',
             'statistics show-periodic の結果、または'
             'Active IQ Unified Manager のレポート'],
            ['3', 'QoS 違反の有無', 'qos statistics volume latency show'],
            ['4', 'Snapshot の世代数と容量',
             'volume snapshot show -fields size / '
             'volume show -fields snapshot-reserve-available'],
            ['5', 'SnapMirror の転送実績',
             'snapmirror show-history -fields transfer-duration,'
             'total-transfer-bytes'],
            ['6', 'ファームウェア更新の有無',
             'system node image show / Active IQ の推奨'],
            ['7', 'Active IQ のリスク',
             'Active IQ Digital Advisor のダッシュボード'],
            ['8', 'Linux：パッケージ更新', 'dnf check-update --security'],
            ['9', 'Linux：ログ肥大化', 'du -sh /var/log/*'],
        ],
        widths=[5, 24, 71], caption='表25-2　週次点検項目',
        align_center_cols=[0])

    b.h2('月次点検')
    b.table(
        ['No', '点検項目', '内容'],
        [
            ['1', '構成バックアップの取得と保管',
             'system configuration backup show / '
             'ホスト側 sosreport'],
            ['2', '容量の中期トレンド分析と増設計画の見直し',
             '3 か月・6 か月先の枯渇予測'],
            ['3', 'リストアテスト',
             'Snapshot からのファイル復旧、'
             'SnapMirror からのボリューム復旧を実際に試す'],
            ['4', 'アカウント棚卸し',
             'security login show / Linux の /etc/passwd'],
            ['5', '証明書の有効期限確認',
             'security certificate show -fields expiration'],
            ['6', 'ONTAP・OS のバージョンとサポート期限確認',
             'version / サポート期限表との突き合わせ'],
            ['7', '障害・変更の振り返り',
             '当月のインシデントと変更作業の記録レビュー'],
        ],
        widths=[5, 34, 61], caption='表25-3　月次点検項目',
        align_center_cols=[0])

    b.h2('構成バックアップ')
    b.code('''# 構成バックアップの状態確認
system configuration backup show

# 手動作成
system configuration backup create -node cluster1-01 \\
  -backup-name manual_$(date +%Y%m%d) -backup-type cluster

# 外部 URL への保存設定（障害時に取り出せる場所へ）
system configuration backup settings modify \\
  -destination ftp://backup.example.local/ontap/ \\
  -username backupuser

system configuration backup settings show''',
           caption='リスト25-2　構成バックアップ')

    b.note('構成バックアップはノードのルートボリュームに'
           '自動保存されるが、ノードが起動不能になると'
           '取り出せない。必ず外部 URL への'
           '自動保存を設定すること。')

    # ================================================== 第26章
    b.h1('監視と通知')

    b.h2('監視の階層')
    b.table(
        ['階層', '仕組み', '検知対象', '通知先'],
        [
            ['ハードウェア', 'System Health Monitor、'
                             'SP/BMC のセンサー',
             'ディスク障害、電源・ファン障害、温度異常',
             'EMS → AutoSupport / SNMP / syslog'],
            ['ONTAP イベント', 'EMS（Event Management System）',
             'テイクオーバー、容量しきい値、認証失敗、'
             'SnapMirror 失敗',
             'メール / SNMP trap / syslog / REST webhook'],
            ['予兆・構成', 'AutoSupport ＋ Active IQ Digital Advisor',
             '既知不具合への該当、構成リスク、'
             'ファームウェア推奨',
             'Active IQ ポータル / メール'],
            ['性能', 'Active IQ Unified Manager、'
                     'NetApp Harvest ＋ Prometheus ＋ Grafana',
             'レイテンシ上昇、IOPS 逸脱、QoS 違反',
             '監視基盤のアラート'],
            ['ホスト', '監視エージェント（Zabbix / Prometheus 等）',
             'マウント断、パス障害、FS 使用率',
             '監視基盤のアラート'],
        ],
        widths=[10, 26, 34, 30], caption='表26-1　監視の階層')

    b.h2('EMS による通知設定')
    b.code('''# イベントの確認
event log show
event log show -severity <=ERROR
event catalog show -message-name *takeover*

# 通知先（メール）の設定
event notification destination create -name mail_storage_admin \\
  -email storage-admin@example.com

# syslog 転送先（Linux 側のログサーバーへ集約）
event notification destination create -name syslog_central \\
  -syslog syslog.example.local

# SNMP trap
event notification destination create -name snmp_nms -snmp nms.example.local:162

# フィルタの作成（EMERGENCY / ALERT / ERROR を対象）
event filter create -filter-name f_critical
event filter rule add -filter-name f_critical -type include \\
  -message-name * -severity EMERGENCY,ALERT,ERROR

# 通知の作成
event notification create -filter-name f_critical \\
  -destinations mail_storage_admin,syslog_central

# メールサーバーの設定
event config modify -mail-server smtp.example.local \\
  -mail-from ontap-cluster1@example.com

event notification show
event filter show
event config show''',
           caption='リスト26-1　EMS の通知設定')

    b.h2('AutoSupport の運用')
    b.table(
        ['種別', '送信タイミング', '内容'],
        [
            ['週次メッセージ', '毎週 1 回', '構成情報、性能サマリ、'
                                            'ログの定期送信'],
            ['イベントトリガー', '特定イベント発生時',
             '障害内容と関連ログ。NetApp 側で自動的に'
             'ケースが起票される場合がある'],
            ['ユーザー起動', '手動実行時',
             'system node autosupport invoke -type all で'
             '任意のタイミングに送信'],
            ['パフォーマンス\nアーカイブ', 'サポート依頼時',
             'system node autosupport invoke-performance-archive'],
        ],
        widths=[16, 20, 64], caption='表26-2　AutoSupport メッセージの種別')

    b.code('''# 状態確認
system node autosupport show -node * -instance
system node autosupport check show
system node autosupport check show-details
system node autosupport destinations show

# 送信履歴と結果
system node autosupport history show -node *
system node autosupport history show-upload-details -node *

# 再送
system node autosupport history retransmit -node cluster1-01 -seq-num 12345

# 計画停止中のケース自動起票を抑止する
system node autosupport invoke -node * -type all \\
  -message "MAINT=4h planned maintenance"''',
           caption='リスト26-2　AutoSupport の運用コマンド')

    b.note('計画停止の前に「MAINT=<時間>h」を含むメッセージを'
           '送信すると、その間の AutoSupport による'
           '自動ケース起票が抑止される。'
           '送信し忘れると、保守作業中に大量のケースが'
           '起票されることになる。')

    b.h2('Harvest + Prometheus + Grafana')
    b.para('NetApp Harvest は ONTAP の REST API から'
           'メトリクスを収集し Prometheus に出力する'
           'オープンソースのツールである。'
           'Grafana の公式ダッシュボードと組み合わせて'
           '性能の可視化基盤を構築できる。')
    b.code('''# harvest.yml（抜粋）
Exporters:
  prometheus1:
    exporter: Prometheus
    port: 12990

Defaults:
  collectors:
    - Rest
    - RestPerf
  exporters:
    - prometheus1
  use_insecure_tls: false

Pollers:
  cluster1:
    datacenter: dc1
    addr: cluster1-mgmt.example.local
    username: harvest_ro
    auth_style: basic_auth
    password: ''',
           caption='リスト26-3　Harvest の設定例')

    b.code('''# ONTAP 側に読み取り専用アカウントを作成する
security login create -user-or-group-name harvest_ro -application http \\
  -authentication-method password -role readonly
security login create -user-or-group-name harvest_ro -application ontapi \\
  -authentication-method password -role readonly''',
           caption='リスト26-4　Harvest 用アカウントの作成')

    b.h2('ホスト側の監視項目')
    b.table(
        ['項目', '監視方法', 'しきい値・条件'],
        [
            ['ファイルシステム使用率', 'df', '警告 80% / 危険 90%'],
            ['inode 使用率', 'df -i', '警告 80%'],
            ['マルチパスのパス数', 'multipath -ll のパス数',
             '設計値を下回ったら警告'],
            ['NFS マウントの生存',
             'timeout 5 stat -f <マウントポイント>',
             'タイムアウトで警告'],
            ['iSCSI セッション数', 'iscsiadm --mode session | wc -l',
             '設計値を下回ったら警告'],
            ['NVMe パス', 'nvme list-subsys',
             'live でないコントローラがあれば警告'],
            ['I/O エラーログ',
             'journalctl のパターン監視（I/O error、'
             'multipath failed path、nfs: server not responding）',
             '出現時に警告'],
            ['ロードアベレージ', 'uptime', 'コア数の 2 倍を継続超過で警告'],
        ],
        widths=[22, 44, 34], caption='表26-3　ホスト側の監視項目')

    # ================================================== 第27章
    b.h1('データ保護')

    b.h2('データ保護機能の整理')
    b.table(
        ['機能', '保護の範囲', 'RPO の目安', '主な用途'],
        [
            ['Snapshot', '同一ボリューム内の過去時点',
             '数分〜1 日（スケジュール次第）',
             '誤削除・誤更新からの復旧'],
            ['SnapRestore', 'ボリューム／ファイル／LUN の巻き戻し',
             '―（Snapshot 依存）', '高速な世代復旧'],
            ['FlexClone', '書き込み可能な複製',
             '―', '検証環境の払い出し、開発用コピー'],
            ['SnapMirror（非同期 DR）',
             '別クラスタへのレプリカ', '5 分〜1 時間',
             '災害対策。DR サイトでの業務再開'],
            ['SnapMirror（SnapVault）',
             '別クラスタでの長期保管', '日次',
             '世代バックアップの長期保存'],
            ['SnapMirror active sync',
             '同期レプリカ（双方向アクセス）', '0（ゼロ RPO）',
             '無停止の業務継続'],
            ['SnapMirror Cloud',
             'オブジェクトストレージへのバックアップ', '日次',
             'クラウドへの長期保管'],
            ['SnapLock', '改ざん防止（WORM）', '―',
             '法規制対応、ランサムウェア対策'],
        ],
        widths=[18, 24, 18, 40], caption='表27-1　データ保護機能の整理')

    b.h2('Snapshot の設計と運用')
    b.code('''# Snapshot ポリシーの確認
volume snapshot policy show

# カスタムポリシーの作成（1時間ごと24世代、日次14世代、週次8世代）
volume snapshot policy create -vserver svm_nfs01 -policy sp_standard \\
  -enabled true \\
  -schedule1 hourly -count1 24 -prefix1 hourly \\
  -schedule2 daily  -count2 14 -prefix2 daily \\
  -schedule3 weekly -count3 8  -prefix3 weekly

# ボリュームへの適用
volume modify -vserver svm_nfs01 -volume vol_appdata_001 \\
  -snapshot-policy sp_standard

# 確認
volume snapshot show -vserver svm_nfs01 -volume vol_appdata_001
volume snapshot show -vserver svm_nfs01 -volume vol_appdata_001 \\
  -fields create-time,size''',
           caption='リスト27-1　Snapshot ポリシーの設定')

    b.h3('Snapshot からの復旧')
    b.code('''# ファイル単位の復旧（NAS：クライアントから .snapshot ディレクトリ経由）
ls /data/appdata/.snapshot/
cp /data/appdata/.snapshot/daily.2026-09-21_0010/importantfile /data/appdata/

# ONTAP からのファイルリストア
volume snapshot restore-file -vserver svm_nfs01 -volume vol_appdata_001 \\
  -snapshot daily.2026-09-21_0010 -path /importantfile

# ボリューム全体の巻き戻し（SnapRestore）
volume snapshot restore -vserver svm_nfs01 -volume vol_appdata_001 \\
  -snapshot daily.2026-09-21_0010''',
           caption='リスト27-2　Snapshot からの復旧')

    b.note('volume snapshot restore はボリューム全体を'
           'その時点に巻き戻す操作であり、'
           'それ以降の変更はすべて失われる。'
           '実行前に必ず現在時点の Snapshot を作成し、'
           '影響範囲を関係者に合意すること。', kind='warn')

    b.h2('SnapMirror（非同期 DR）')
    b.code('''# 1. クラスタピアリング（両クラスタで実施）
cluster peer create -peer-addrs 192.168.30.31,192.168.30.32 \\
  -ipspace Default
cluster peer show

# 2. SVM ピアリング
vserver peer create -vserver svm_nfs01 -peer-vserver svm_nfs01_dr \\
  -peer-cluster cluster2 -applications snapmirror
vserver peer show

# 3. デスティネーションボリュームの作成（DP タイプ）
volume create -vserver svm_nfs01_dr -volume vol_appdata_001_dr \\
  -aggregate aggr1_dr -size 2TB -type DP

# 4. 関係の作成（MirrorAllSnapshots または MirrorAndVault）
snapmirror create -source-path svm_nfs01:vol_appdata_001 \\
  -destination-path svm_nfs01_dr:vol_appdata_001_dr \\
  -policy MirrorAllSnapshots -schedule hourly

# 5. 初期化（ベースラインコピー）
snapmirror initialize -destination-path svm_nfs01_dr:vol_appdata_001_dr

# 6. 状態確認
snapmirror show
snapmirror show -fields state,status,healthy,lag-time,last-transfer-size''',
           caption='リスト27-3　SnapMirror の構築')

    b.table(
        ['ポリシー', '動作'],
        [
            ['MirrorAllSnapshots',
             'ソースのすべての Snapshot を複製する。DR 用途の標準'],
            ['MirrorLatest', '最新の Snapshot のみ複製'],
            ['XDPDefault（Vault）',
             'デスティネーション側で独自の保持世代を持つ。長期保管用途'],
            ['MirrorAndVault',
             'DR と長期保管を兼ねる。ソースより長い世代を保持できる'],
            ['Sync / StrictSync', '同期レプリケーション'],
        ],
        widths=[24, 76], caption='表27-2　SnapMirror ポリシー')

    b.h3('DR 切り替えの手順')
    b.code('''# 【DR サイトでの業務再開】
# 1. 関係を停止し、デスティネーションを書き込み可能にする
snapmirror quiesce -destination-path svm_nfs01_dr:vol_appdata_001_dr
snapmirror break -destination-path svm_nfs01_dr:vol_appdata_001_dr

# 2. ボリュームをマウントし LIF を有効化
volume mount -vserver svm_nfs01_dr -volume vol_appdata_001_dr \\
  -junction-path /appdata
network interface modify -vserver svm_nfs01_dr -lif lif_dr_01 -status-admin up

# 3. ホスト側でマウント先を DR の IP に切り替えて再マウント

# 【本サイト復旧後の切り戻し】
# 4. 逆方向に再同期（DR → 本番）
snapmirror resync -source-path svm_nfs01_dr:vol_appdata_001_dr \\
  -destination-path svm_nfs01:vol_appdata_001

# 5. 差分が追いついたら再度 break し、方向を元に戻す
snapmirror break -destination-path svm_nfs01:vol_appdata_001
snapmirror resync -source-path svm_nfs01:vol_appdata_001 \\
  -destination-path svm_nfs01_dr:vol_appdata_001_dr''',
           caption='リスト27-4　DR 切り替えと切り戻し')

    b.note('DR 切り替え手順は、年に 1 回は実際に訓練すること。'
           '手順書だけがあって実施経験がない場合、'
           '本番の災害時には高い確率で失敗する。'
           '訓練では「切り戻し」まで含めて実施する。')

    b.h2('SnapVault（長期保管）')
    b.code('''snapmirror create -source-path svm_nfs01:vol_appdata_001 \\
  -destination-path svm_vault:vol_appdata_001_vault \\
  -policy XDPDefault -schedule daily

snapmirror initialize -destination-path svm_vault:vol_appdata_001_vault

# 保持ルールの確認
snapmirror policy show -policy XDPDefault
snapmirror policy add-rule -vserver svm_vault -policy XDPDefault \\
  -snapmirror-label monthly -keep 36''',
           caption='リスト27-5　SnapVault の設定')

    b.h2('バックアップ・リストアの検証')
    b.table(
        ['No', '検証項目', '頻度'],
        [
            ['1', 'Snapshot からのファイル単位リストア', '月次'],
            ['2', 'SnapRestore によるボリューム巻き戻し（検証環境）', '四半期'],
            ['3', 'SnapMirror デスティネーションからの読み取り確認', '月次'],
            ['4', 'DR 切り替えの実地訓練', '年次'],
            ['5', 'SnapVault からの世代復旧', '四半期'],
        ],
        widths=[5, 70, 25], caption='表27-3　リストア検証の計画',
        align_center_cols=[0])

    # ================================================== 第28章
    b.h1('性能管理')

    b.h2('性能の見方')
    b.table(
        ['指標', '意味', '注意点'],
        [
            ['IOPS', '1 秒あたりの I/O 回数',
             'ブロックサイズとセットで見る。'
             '4KB の 10 万 IOPS と 1MB の 1 万 IOPS は帯域が異なる'],
            ['スループット', '1 秒あたりの転送量',
             'シーケンシャルワークロードの指標'],
            ['レイテンシ', 'I/O 1 件あたりの応答時間',
             '業務影響に最も直結する。平均だけでなく'
             '95/99 パーセンタイルを見る'],
            ['使用率（utilization）', 'ノード CPU やディスクの使用率',
             '70% を超えると待ち行列が伸びてレイテンシが上がる'],
            ['ヘッドルーム', '残り性能容量',
             'Active IQ Unified Manager が算出。'
             '増設計画の判断材料'],
        ],
        widths=[16, 26, 58], caption='表28-1　性能指標の見方')

    b.h2('統計の取得')
    b.code('''# システム全体（5 秒間隔で 12 回）
statistics show-periodic -object system -interval 5 -iterations 12

# ノード別
statistics show-periodic -object system -instance cluster1-01 \\
  -interval 5 -iterations 12

# ボリューム別のレイテンシと IOPS
statistics volume show -interval 5 -iterations 6

# 最も負荷の高いオブジェクトを特定
statistics top client show
statistics top file show

# ディスク応答時間
statistics disk show -interval 5 -iterations 6

# LIF ごとのネットワーク統計
statistics show -object lif -counter recv_data,sent_data''',
           caption='リスト28-1　統計の取得')

    b.h2('QoS（品質制御）')
    b.table(
        ['種類', '設定内容', '用途'],
        [
            ['シーリング（上限）',
             'max-throughput で IOPS または MB/s の上限を設定',
             '特定ワークロードが他へ与える影響を抑える'],
            ['フロア（下限）',
             'min-throughput で最低保証を設定',
             '重要ワークロードの性能を保証する'],
            ['Adaptive QoS',
             'ボリュームサイズに比例して上限・下限を自動調整',
             '容量が変動する環境。運用の手間が少ない'],
        ],
        widths=[18, 42, 40], caption='表28-2　QoS の種類')

    b.code('''# 上限の設定
qos policy-group create -policy-group pg_limit_dev -vserver svm_nfs01 \\
  -max-throughput 5000IOPS
volume modify -vserver svm_nfs01 -volume vol_dev_001 \\
  -qos-policy-group pg_limit_dev

# 下限（フロア）の設定
qos policy-group create -policy-group pg_floor_db -vserver svm_san01 \\
  -min-throughput 10000IOPS
volume modify -vserver svm_san01 -volume vol_lun_appsv01 \\
  -qos-policy-group pg_floor_db

# Adaptive QoS（既定テンプレート：extreme / performance / value）
qos adaptive-policy-group create -policy-group apg_perf -vserver svm_nfs01 \\
  -expected-iops 500IOPS/TB -peak-iops 2000IOPS/TB -absolute-min-iops 100IOPS
volume modify -vserver svm_nfs01 -volume vol_appdata_001 \\
  -qos-adaptive-policy-group apg_perf

# 効果の確認
qos statistics volume latency show -vserver svm_nfs01 -iterations 10
qos statistics volume performance show -iterations 10
qos policy-group show''',
           caption='リスト28-2　QoS の設定')

    b.note('フロア（下限）を設定すると、その分の性能が'
           'システム全体から予約される。'
           '過大なフロアを多数設定すると、'
           '設定していないワークロードが極端に遅くなる。'
           'まずシーリングで暴れるワークロードを抑え、'
           'それでも足りない場合にフロアを検討する。')

    b.h2('性能問題の切り分け手順')
    b.numbers([
        '事象の確認：いつから、どのワークロードが、'
        'どの程度遅いのか。ベースライン（第24章）と比較する。',
        '層の特定：アプリ → OS → ネットワーク → ストレージの'
        'どこで時間を消費しているか。'
        'ホスト側の iostat の await と、'
        'ONTAP 側のボリュームレイテンシを突き合わせる。',
        'ONTAP 側が遅い場合：ノード CPU 使用率、'
        'ディスク使用率、QoS の上限到達、'
        '他ワークロードとの競合を確認する。',
        'ネットワークが疑わしい場合：パケットロス、'
        '再送、MTU 不一致、リンク速度・デュプレックスを確認する。',
        'ホストが疑わしい場合：CPU 待ち、メモリ不足、'
        'キュー深度、マルチパスの偏り、'
        'nconnect の有無を確認する。',
    ])

    b.code('''# ホスト側の切り分け
iostat -xz 5
sar -n DEV 5 12
sar -n EDEV 5 12          # ネットワークエラー
nfsstat -c
mountstats /data/appdata | head -40

# ONTAP 側の切り分け
statistics show-periodic -object system -interval 5 -iterations 12
qos statistics volume latency show -iterations 10
statistics top client show
network port show -fields speed-oper,mtu,health-status''',
           caption='リスト28-3　性能問題の切り分けコマンド')

    b.para('qos statistics volume latency show の出力では、'
           'レイテンシがどのコンポーネント'
           '（ネットワーク、ポリシーグループ、データ処理、'
           'ディスク、クラスタ相互接続）で発生しているかが'
           '内訳で表示される。ここが切り分けの起点になる。')

    # ================================================== 第29章
    b.h1('可用性運用（HA）')

    b.h2('HA の仕組み')
    b.bullets([
        'HA ペアの 2 ノードは HA インターコネクトで接続され、'
        '書き込みログ（NVRAM/NVMEM）を相互にミラーする。',
        '片系が停止すると、相手ノードがディスクの所有権を引き取り'
        '（テイクオーバー）、LIF を引き継いでサービスを継続する。',
        '自動テイクオーバーは、パニック、'
        'ハードウェア障害、ハードウェア支援テイクオーバー'
        '（SP/BMC 経由の通知）などで発動する。',
        '復旧後はギブバックで元のノードへ戻す。'
        '自動ギブバックの有効／無効は設定で選べる。',
    ])

    b.h2('状態の確認')
    b.code('''storage failover show
storage failover show -instance
storage failover show -fields node,partner-name,possible,state,takeover-reason

# HA 相互接続の状態
cluster ha show
storage failover progress show

# テイクオーバー可否が false の場合、その理由を確認する
storage failover show -fields possible,reason''',
           caption='リスト29-1　HA 状態の確認')

    b.h2('手動テイクオーバー')
    b.code('''# 1. クラスタ状態と epsilon の位置を確認
cluster show -epsilon *

# 2. （必要な場合）epsilon を、引き継がれない健全なノードへ移す
set -privilege advanced
cluster modify -node cluster1-01 -epsilon false
cluster modify -node cluster1-02 -epsilon true
set -privilege admin

# 3. データ LIF の移行（immediate オプションを使う場合は必須）
network interface migrate-all -node cluster1-01

# 4. テイクオーバーの実行
storage failover takeover -ofnode cluster1-01

# 5. 進捗確認
storage failover show-takeover
storage failover show''',
           caption='リスト29-2　手動テイクオーバーの手順')

    b.table(
        ['オプション', '用途'],
        [
            ['-skip-lif-migration-before-takeover true',
             'LIF 移行を待たずにテイクオーバーする'],
            ['-allow-disk-inventory-mismatch true',
             'ディスク構成の不一致を許容する'],
            ['-option allow-version-mismatch',
             'バージョン不一致を許容する（アップグレード作業中）'],
            ['-bypass-optimization true',
             '最適化処理を省略して即時に実行'],
            ['-option immediate',
             '即時テイクオーバー。事前に'
             'network interface migrate-all を必ず実行すること'],
        ],
        widths=[38, 62], caption='表29-1　テイクオーバーの主なオプション')

    b.note('「-option immediate」を LIF 移行なしで実行すると、'
           'skip-lif-migration-before-takeover を指定していなくても'
           'データ LIF の移行が大幅に遅れる。'
           '必ず先に network interface migrate-all を実行すること。',
           kind='warn')

    b.h2('ギブバック')
    b.code('''# 相手ノードが「waiting for giveback」であることを確認
storage failover show

# ギブバック実行
storage failover giveback -ofnode cluster1-01

# 進捗と拒否（veto）の確認
storage failover show-giveback

# LIF を home ポートへ戻す
network interface revert -vserver * -lif *
network interface show -fields is-home''',
           caption='リスト29-3　ギブバックの手順')

    b.table(
        ['veto の種類', '意味と対処'],
        [
            ['vfiler_low_level',
             'SMB セッションが原因。セッションを終了するか、'
             '該当アプリケーションを停止する'],
            ['Disk Check',
             '障害ディスク／バイパスディスクが残っている。'
             '除去してから再実行する。サニタイズ中なら完了を待つ'],
            ['Lock Manager',
             'SMB アプリケーションがファイルを開いている。'
             '正常終了させるか、該当ボリュームを別の階層へ移動する'],
            ['Lock Manager NDO',
             'ロックのミラーリング中。完了を待つ'],
        ],
        widths=[22, 78], caption='表29-2　ギブバックのソフト veto と対処')

    b.note('veto にはソフト veto（上書き可能）と'
           'ハード veto（上書き不可）がある。'
           'ソフト veto を -override-vetoes true で'
           '強制的に無視することはできるが、'
           '表29-2 に挙げたものは無視すべきでない。'
           '原因を解消してから再実行すること。', kind='warn')

    b.h2('テイクオーバー／ギブバックのテスト')
    b.para('本番稼働前、および年 1 回の定期点検で'
           'テイクオーバーとギブバックを実施する。'
           '業務影響を確認する重要な工程である。')
    b.numbers([
        '業務側にテスト実施を通知し、実施時間帯を合意する。',
        'AutoSupport に MAINT メッセージを送信する。',
        'ホスト側で I/O を流し続ける状態を作る。',
        'テイクオーバーを実行し、I/O が継続することを確認する。',
        'ホスト側のマルチパス／NFS の挙動を記録する。',
        'ギブバックを実行し、LIF が home に戻ることを確認する。',
        '結果を記録し、瞬断時間を測定して記録する。',
    ])

    b.h2('ノードの計画停止')
    b.code('''# テイクオーバー無しでノードを停止する（保守作業時）
system node halt -node cluster1-01 -inhibit-takeover true
system node reboot -node cluster1-01 -inhibit-takeover true

# 自動ギブバックの制御
storage failover modify -node cluster1-01 -auto-giveback false
storage failover modify -node cluster1-01 -auto-giveback true

# 自動テイクオーバーの無効化（保守中に誤発動させない）
storage failover modify -node cluster1-02 -onfailure false''',
           caption='リスト29-4　ノードの計画停止')

    # ================================================== 第30章
    b.h1('ONTAP のバージョンアップ')

    b.h2('アップグレード方式')
    b.table(
        ['方式', '内容', '適用条件'],
        [
            ['自動無停止アップグレード\n（ANDU）',
             'System Manager から実行。事前チェック、'
             'イメージ配布、ノードごとの更新、'
             'テイクオーバー／ギブバックを自動化',
             '推奨。ほとんどのケースでこれを使う'],
            ['手動無停止アップグレード',
             'CLI でノードごとに手動実行',
             '自動化が使えない特殊構成'],
            ['停止を伴うアップグレード',
             '全ノードを同時に更新',
             '業務停止が許容され、最短時間で完了させたい場合'],
        ],
        widths=[20, 46, 34], caption='表30-1　アップグレード方式')

    b.h2('事前準備')
    b.table(
        ['No', '準備項目', '内容'],
        [
            ['1', 'ターゲットバージョンの決定',
             'アップグレードパスの確認。'
             '現在版から直接上げられるか、中間版を経由するかを確認する'],
            ['2', 'アップグレードパスの確認',
             'NetApp が公開するアップグレードパス表で'
             '直接パスの可否を確認する。'
             '多段アップグレードが必要な場合がある'],
            ['3', '構成の健全性確認',
             'Active IQ Config Advisor の実行、'
             'system health alert show の解消'],
            ['4', '容量の確認',
             'ルートボリュームの空き容量。'
             'イメージ配置に必要な容量を確保する'],
            ['5', 'バックアップ',
             '構成バックアップの取得、'
             'SnapMirror の同期完了確認'],
            ['6', 'ホスト側の確認',
             'マルチパスの全パス正常、'
             'NFS の hard マウント、'
             'タイムアウト値が推奨値であること'],
            ['7', 'イメージの入手',
             'NetApp サポートサイトからソフトウェアイメージを'
             'ダウンロードし、HTTP/FTP サーバーに配置する'],
            ['8', '実施計画',
             '実施日時、所要時間、影響範囲、'
             '中止判断基準、切り戻し手順の合意'],
        ],
        widths=[5, 24, 71], caption='表30-2　アップグレードの事前準備',
        align_center_cols=[0])

    b.note('ホスト側のタイムアウト値が推奨値でないと、'
           'アップグレード中のテイクオーバー／ギブバックで'
           'I/O が失敗する。iSCSI の replacement_timeout=5、'
           'NFS の hard マウント、マルチパスの no_path_retry=queue を'
           '事前に必ず確認すること。これが'
           'アップグレード作業で最も多い失敗原因である。', kind='warn')

    b.h2('事前チェックの実行')
    b.code('''# イメージのダウンロード
system node image get -node * -package \\
  http://repo.example.local/ontap/9.18.1_image.tgz -replace-package true

system node image show
system node image show-update-progress

# 事前チェック（System Manager では「検証」ボタン）
cluster image validate -version 9.18.1
cluster image show-update-progress''',
           caption='リスト30-1　イメージ配置と事前チェック')

    b.para('事前チェックでは、次のような項目が検証される。'
           '警告が出た項目はすべて内容を確認し、'
           '解消または許容判断をしてから実行に移る。')
    b.bullets([
        'クラスタとノードの健全性、HA の状態',
        'アップグレードパスの妥当性',
        'ディスクとシェルフのファームウェア版数',
        'SnapMirror 関係の状態',
        '非推奨または削除される機能の使用有無',
        'LIF のフェイルオーバー設定',
        'SAN 構成の妥当性',
    ])

    b.h2('自動無停止アップグレード（ANDU）の実行')
    b.code('''# 実行
cluster image update -version 9.18.1

# 進捗の監視
cluster image show-update-progress

# 一時停止／再開／中止
cluster image pause-update
cluster image resume-update
cluster image cancel-update''',
           caption='リスト30-2　ANDU の実行')

    b.para('ANDU は次の順序で処理を進める。'
           '2 ノードクラスタではおおむね 1 ペアあたり'
           '30 分〜1 時間を見込む。')
    b.numbers([
        '事前チェックの再実行',
        'ノード 1 の LIF を移行し、ノード 2 がテイクオーバー',
        'ノード 1 を新バージョンで再起動',
        'ノード 2 からノード 1 へギブバック、LIF を復帰',
        'ノード 2 について同様の処理',
        '事後チェックの実行',
    ])

    b.h2('アップグレード後の確認')
    b.code('''# バージョンの確認
version
system node image show
cluster image show

# 健全性
cluster show
system health status show
system health alert show
storage failover show

# LIF が home に戻っているか
network interface show -fields is-home,curr-node,curr-port
network interface revert -vserver * -lif *

# SAN 構成の確認
lun show -fields mapped
vserver iscsi interface show
vserver nvme subsystem map show

# SnapMirror の再開確認
snapmirror show -fields state,healthy,lag-time

# EMS のエラー
event log show -severity <=ERROR -time >-2h''',
           caption='リスト30-3　アップグレード後の確認')

    b.code('''# ホスト側の確認
multipath -ll                    # 全パス active ready running
iscsiadm --mode session          # セッション数が設計値どおり
nvme list-subsys                 # 全コントローラ live
df -hT                           # マウントが維持されている
journalctl -p err -S "2 hours ago" | grep -iE "i/o|multipath|nfs"''',
           caption='リスト30-4　アップグレード後のホスト側確認')

    b.h2('ファームウェアの更新')
    b.para('ONTAP 本体のほかに、次のファームウェアがある。'
           'ONTAP 9.10.1 以降では自動更新機能も利用できる。')
    b.table(
        ['対象', '内容', '更新方法'],
        [
            ['サービスプロセッサ\n（SP / BMC）',
             'ノードの帯域外管理プロセッサ',
             'ONTAP イメージに同梱され自動更新されることが多い。'
             '手動は system service-processor image update'],
            ['ディスクファームウェア', 'ドライブのファームウェア',
             'storage disk firmware update。'
             '自動更新が既定で有効'],
            ['ディスク認定パッケージ\n（DQP）',
             '新しいドライブを認識するための定義',
             'storage disk update-qual-devices'],
            ['シェルフファームウェア', 'ディスクシェルフのモジュール',
             'ONTAP に同梱。自動更新が既定'],
            ['システムファームウェア\n（BIOS）',
             'コントローラの BIOS',
             'ONTAP イメージに同梱'],
        ],
        widths=[16, 30, 54], caption='表30-3　ファームウェアの種類')

    b.code('''# 自動更新の設定確認
system node image update-progress show
system node autoupdate show
system node autoupdate modify -enable true

# ディスクファームウェアの状態
storage disk show -fields disk,firmware-revision
storage firmware download-status show''',
           caption='リスト30-5　ファームウェア更新の確認')
