# -*- coding: utf-8 -*-
"""第2部 NetApp ONTAP 構築編（第10章〜第19章）"""


def build(b):
    # ================================================== 第10章
    b.h1('NetApp 製品ラインナップと ONTAP のバージョン体系')

    b.h2('ONTAP を搭載するプラットフォーム')
    b.table(
        ['系列', '位置付け', '主な用途', '備考'],
        [
            ['AFF A シリーズ', 'オールフラッシュの主力機',
             '基幹 DB、仮想化基盤、混在ワークロード',
             'NVMe SSD 搭載。A20 / A30 / A50 / A70 / A90 / A1K など'],
            ['AFF C シリーズ', '大容量 QLC フラッシュ',
             '容量重視のファイルサービス、バックアップ先',
             'C30 / C60 / C80 など。A シリーズより単価が低い'],
            ['FAS シリーズ', 'ハイブリッド（HDD ＋ フラッシュキャッシュ）',
             'アーカイブ、二次ストレージ',
             '容量単価を優先する用途'],
            ['ASA シリーズ', 'SAN 専用機',
             'ブロックストレージ専用用途',
             '全パスをアクティブ最適化（symmetric active/active）'],
            ['ASA r2 シリーズ', 'SAN 専用の新世代',
             'SAN のみを使う顧客向けに簡素化された ONTAP 体験',
             'ASA A1K / A90 / A70 / A50 / A30 / A20 / C30。'
             'セットアップ手順が通常機と異なる'],
            ['AFX', '分離アーキテクチャの新系列',
             '大規模・AI 系ワークロード',
             '専用のリリースノートが提供される'],
            ['ONTAP Select', 'ソフトウェア版 ONTAP',
             '汎用サーバー上での ONTAP、ROBO、検証環境',
             'VMware ESXi または KVM 上の VM として稼働'],
            ['Cloud Volumes ONTAP', 'クラウド版 ONTAP',
             'AWS / Azure / Google Cloud 上のデータサービス',
             'オンプレミスと SnapMirror で連携'],
        ],
        widths=[15, 21, 28, 36], caption='表10-1　ONTAP 搭載プラットフォーム')

    b.note('ASA r2 系および AFX は、本書が扱う AFF / FAS / ASA とは'
           'クラスタセットアップの手順が異なる。'
           '該当機種を導入する場合は、NetApp が提供する'
           '機種別のセットアップ手順に従うこと。')

    b.h2('ONTAP 9 のリリースとサポート')
    b.para('ONTAP 9.8 以降、NetApp は年 2 回（第 2 四半期と第 4 四半期を目安）'
           '新リリースを提供している。導入・更新の計画は'
           'このサイクルを前提に立てる。')
    b.table(
        ['バージョン', 'リリース時期', '本書時点（2026年9月）の位置付け'],
        [
            ['9.19.1', '2026年7月', '最新リリース'],
            ['9.18.1', '2025年11月', '直前のリリース。'
                                     'ARP/AI が新規ボリュームで既定有効になる'],
            ['9.17.1', '2025年9月', '導入実績が積み上がった安定版'],
            ['9.16.1', '2025年1月', '安定版'],
            ['9.15.1', '2024年7月', '―'],
            ['9.14.1', '2024年1月', '―'],
            ['9.13.1', '2023年6月', '―'],
            ['9.12.1', '2023年2月', '―'],
            ['9.11.1', '2022年7月', '―'],
            ['9.10.1', '2022年1月', 'これより前の版は Limited Support または'
                                    'Self-Service Support の可能性が高い'],
        ],
        widths=[16, 20, 64], caption='表10-2　ONTAP 9 のリリース時期',
        align_center_cols=[0, 1])

    b.note('サポートレベル（Full / Limited / Self-Service）は'
           'NetApp サポートサイトの Version Support ページで確認できる。'
           '保守契約があっても、Self-Service Support に落ちた版では'
           '新規のバグ修正が提供されない。'
           '運用中のクラスタは Full Support の版に保つことを原則とする。')

    b.h2('新しい版で追加された主な機能')
    b.table(
        ['バージョン', '領域', '主な追加機能'],
        [
            ['9.19.1', 'データ保護',
             'SnapMirror active sync の NAS（NFS/SMB）対応、'
             'SnapMirror synchronous での改ざん防止 Snapshot ロック対応、'
             'SnapMirror cloud の S3 バケット上限を 100 に拡張'],
            ['9.19.1', 'ネットワーク',
             'NFSv4.2 を NFSv4.1 と独立して SVM 単位で制御可能に。'
             'LIF フェイルオーバーの system-defined ポリシーが'
             'ブロードキャストドメイン内の任意ノードへ拡張。'
             'TCP の損失回復（PRR / RACK）を実装'],
            ['9.19.1', 'NAS 性能',
             '小規模ディレクトリ（2MB 以下・約 25,000 ファイル）の'
             '同時一覧要求に CPU を多く割り当てる改善'],
            ['9.18.1', 'セキュリティ',
             'FlexGroup ボリュームが ARP/AI に対応し FlexVol と機能同等に。'
             '新規クラスタおよび 9.18.1 へのアップグレード後、'
             'AFF A/C、ASA、ASA r2 の新規ボリュームで'
             '12 時間の猶予後に ARP/AI が既定有効化'],
            ['9.18.1', 'ネットワーク',
             'IPsec ハードウェアオフロードの IPv6 対応、'
             'OpenSSL のポスト量子暗号アルゴリズム対応、'
             'クラスタ相互接続ネットワークと HA 間通信の暗号化'],
            ['9.18.1', 'SAN', 'NVMe コピーオフロード'],
            ['9.17.1', 'セキュリティ',
             'RBAC の JIT（Just In Time）権限昇格、'
             'Microsoft Entra を SAML IdP として利用可能に、'
             'HSTS 対応、IPsec のポスト量子事前共有鍵'],
            ['9.17.1', 'データ保護',
             'SnapMirror active sync の NVMe/TCP・NVMe/FC 対応（2ノード）、'
             'ONTAP Cloud Mediator の提供開始'],
            ['9.17.1P5', 'セキュリティ',
             'ARP が Hyper-V、KVM、OpenStack のハイパーバイザーに対応'],
        ],
        widths=[10, 14, 76], caption='表10-3　9.17.1 以降の主な追加機能')

    b.h2('バージョン選定の考え方')
    b.numbers([
        '新規導入では、リリースから半年以上経過し P リリース'
        '（パッチ版）が複数出ている版を選ぶ。'
        '本書時点では 9.17.1 系または 9.18.1 系が該当する。',
        '必要な機能が特定バージョン以降でしか使えない場合は、'
        'その版を最低要件とする（例：FlexGroup での ARP/AI は 9.18.1 以降）。',
        'ホスト OS・ハイパーバイザー・バックアップソフトとの'
        '組み合わせを IMT で確認し、全体が成立する版を選ぶ。',
        'クラスタ内のノードは原則同一バージョンに揃える。'
        'アップグレード作業中の一時的な混在のみ許容される。',
    ])

    # ================================================== 第11章
    b.h1('ONTAP アーキテクチャ')

    b.h2('物理構成要素')
    b.table(
        ['要素', '説明'],
        [
            ['ノード', 'ONTAP が動作するストレージコントローラ 1 台。'
                       'CPU、メモリ、NVRAM（またはNVMEM）、'
                       'ネットワークポート、ストレージポートを持つ。'],
            ['HA ペア', '2 台のノードを相互接続した組。'
                        '一方のノードが停止すると、もう一方が'
                        'そのディスクと LIF を引き継ぐ（テイクオーバー）。'],
            ['ディスクシェルフ', 'ディスクドライブを収容する筐体。'
                                 'ノードとは SAS または NVMe で接続する。'],
            ['クラスタ相互接続', 'ノード間のデータ／制御通信を行う専用ネットワーク。'
                                 '2 ノード構成ではスイッチレス構成も可能。'
                                 'スイッチ構成では MTU 9000 が必須。'],
            ['クラスタ管理 LIF', 'クラスタ全体を管理するための単一 IP。'
                                 'ノード障害時は他ノードへフェイルオーバーする。'],
            ['ノード管理 LIF', '各ノード個別の管理 IP。'
                               'ノード固有の操作に使用する。'],
            ['SP / BMC', 'ノードの帯域外管理プロセッサ。'
                         'ONTAP が停止していても電源操作とコンソール接続ができる。'],
        ],
        widths=[20, 80], caption='表11-1　物理構成要素')

    b.h2('論理構成要素')
    b.table(
        ['階層', '要素', '説明'],
        [
            ['1', 'ディスク／パーティション',
             '物理ドライブ。ADP（Advanced Drive Partitioning）を使う場合は、'
             '1 本のドライブを root 用と data 用に分割して使用する。'],
            ['2', 'RAID グループ',
             '複数ディスクを RAID-DP（2 台故障耐性）または'
             'RAID-TEC（3 台故障耐性）で束ねた単位。'],
            ['3', 'ローカル階層（aggregate）',
             '1 つ以上の RAID グループから構成される容量プール。'
             'ボリュームの配置先。'],
            ['4', 'SVM（Storage VM）',
             '論理的なストレージサーバー。'
             '固有のボリューム、LIF、プロトコル設定、名前空間、'
             '管理者アカウントを持つ。'],
            ['5', 'ボリューム（FlexVol / FlexGroup）',
             'データの格納単位。Snapshot、SnapMirror、QoS、'
             '効率化機能の適用単位でもある。'],
            ['6', 'qtree / ディレクトリ / LUN / ネームスペース',
             'NAS ではボリューム内のディレクトリや qtree、'
             'SAN ではボリューム内に置く LUN（SCSI）または'
             'ネームスペース（NVMe）。'],
        ],
        widths=[6, 22, 72], caption='表11-2　論理構成の階層',
        align_center_cols=[0])

    b.h2('SVM とマルチテナンシー')
    b.para('SVM は ONTAP の中核概念であり、次の特性を持つ。')
    b.bullets([
        'クラスタ内のすべてのノードにまたがって存在する。'
        'ボリュームはどのノードのローカル階層にも配置でき、'
        'ノード間をオンラインで移動できる（volume move）。',
        'SVM ごとに独立した名前空間を持つ。NAS クライアントから見ると'
        '1 台のファイルサーバーに見える。',
        'SVM ごとにプロトコル（NFS / SMB / iSCSI / FC / NVMe / S3）を'
        '個別に有効化する。',
        'SVM 管理者を作成すると、その SVM の範囲内だけを'
        '管理させる委譲ができる。部門別・システム別の分離に使う。',
        'SVM の種類には、クラスタ全体を管理する admin SVM、'
        'ノード固有の node SVM、データを提供する data SVM がある。'
        '通常「SVM を作る」と言えば data SVM を指す。',
    ])

    b.h2('ネットワークの論理構成')
    b.table(
        ['要素', '説明'],
        [
            ['物理ポート', 'e0a、e0b、e3a などのイーサネットポート。'],
            ['インターフェイスグループ（ifgrp）',
             '複数の物理ポートを束ねた論理ポート。'
             'multimode_lacp、multimode、singlemode がある。'],
            ['VLAN ポート', '物理ポートまたは ifgrp 上に作る VLAN タグ付きポート。'
                            'a0a-120 のように表記する。'],
            ['ブロードキャストドメイン',
             '同一の L2 到達性を持つポートの集合。'
             'MTU を属性として持ち、所属ポートは同じ MTU になる。'],
            ['IPspace', 'ネットワークの名前空間。'
                        'IP アドレスの重複を許す必要がある'
                        'マルチテナント環境で使用する。'
                        '通常は既定の Default IPspace を使う。'],
            ['サブネット', 'IP アドレスプール。LIF 作成時に'
                           '自動でアドレスを割り当てるために使う。'],
            ['LIF', 'IP アドレスを持つ論理インターフェイス。'
                    'サービスポリシー（data-nfs、data-iscsi、'
                    'cluster-mgmt など）で役割が決まる。'],
            ['フェイルオーバーグループ',
             'LIF が移動できるポートの集合。'
             'ONTAP 9.19.1 では system-defined ポリシーが'
             'ブロードキャストドメイン内の任意の利用可能ポートへ'
             '拡張されるよう改善された。'],
        ],
        widths=[22, 78], caption='表11-3　ネットワークの論理構成要素')

    b.note('iSCSI と NVMe-oF の LIF はフェイルオーバーしない設計が基本である。'
           'これらはホスト側のマルチパスで冗長を取るため、'
           'LIF を移動させると逆にホストの経路管理が乱れる。'
           'NFS / SMB の LIF はフェイルオーバーさせる。')

    b.h2('クォーラムと epsilon')
    b.para('クラスタは過半数のノードが正常であること（クォーラム）を'
           '前提に動作する。偶数ノード構成で票が割れた場合に'
           '決着をつけるため、1 ノードに epsilon という追加の'
           '投票権が付与される。')
    b.bullets([
        'テイクオーバーを実行する前に、epsilon が'
        '「引き継がれる側でない健全なノード」にあることを確認する。',
        '2 ノードクラスタでは、クラスタ HA モードが有効になり、'
        'epsilon ではなく HA インターコネクトによる'
        '専用の調停が行われる。',
    ])

    # ================================================== 第12章
    b.h1('導入前の設計とワークシート')

    b.h2('設置前に確定させる情報')
    b.para('クラスタセットアップウィザードは対話形式で値を尋ねてくる。'
           '入力途中で値が分からないと作業が止まるため、'
           '次の情報を事前にすべて確定させ、'
           'ワークシートに記入しておく。')

    b.table(
        ['分類', '項目', '内容・制約', '記入欄'],
        [
            ['クラスタ', 'クラスタ名',
             '先頭は英字、44 文字未満。使用可能な記号は「.」「-」「_」', '　'],
            ['クラスタ', 'クラスタ管理 LIF の IP', 'データネットワーク上の一意の IP', '　'],
            ['クラスタ', 'ネットマスク／プレフィックス長', '例：255.255.255.0 / 64', '　'],
            ['クラスタ', 'デフォルトゲートウェイ', '管理ネットワークのルータ IP', '　'],
            ['クラスタ', 'クラスタ管理 LIF のポート',
             'データネットワークに接続された物理ポート', '　'],
            ['クラスタ', '管理者（admin）パスワード',
             '8 文字以上、英字と数字を各 1 文字以上。'
             'ワークシートには記録しない', '（別管理）'],
            ['ノード', 'ノード管理 LIF の IP', 'ノードごとに一意', '　'],
            ['ノード', 'ノード管理 LIF のポート', '管理ネットワーク接続ポート', '　'],
            ['ノード', '設置場所（任意）', '例：Lab 5, Row 7, Rack B', '　'],
            ['プライベート', 'クラスタネットワークポート',
             '既定値の使用を推奨。スイッチ構成では MTU 9000 必須', '　'],
            ['プライベート', 'クラスタネットワークのネットマスク',
             '既定値の使用を推奨', '　'],
            ['プライベート', 'クラスタインターフェイスの IP',
             'ノードごと・ポートごと。同一サブネット内', '　'],
            ['名前解決', 'DNS ドメイン名', '英数字。複数はカンマまたは空白区切り', '　'],
            ['名前解決', 'DNS サーバー IP', '複数はカンマまたは空白区切り', '　'],
            ['時刻', 'NTP サーバー IP', 'Linux ホストと同じサーバーを指定する', '　'],
            ['ライセンス', '機能ライセンスキー（NLF）',
             'NetApp サポートサイトの My Support > Software Licenses から取得', '　'],
        ],
        widths=[10, 20, 52, 18], caption='表12-1　クラスタセットアップ ワークシート')

    b.h2('ストレージ設計')
    b.table(
        ['項目', '設計の考え方'],
        [
            ['RAID タイプ',
             '既定は RAID-DP（パリティ 2 本、2 台同時故障に耐える）。'
             '大容量ドライブ（概ね 6TB 超）や再構築時間が長い構成では'
             'RAID-TEC（パリティ 3 本）を検討する。'],
            ['RAID グループサイズ',
             '大きくすると容量効率が上がるが再構築時間が延びる。'
             'ドライブ種別ごとの既定値をそのまま使うのが原則。'],
            ['ホットスペア',
             'ドライブ種別・サイズごとに最低 1 本、'
             'HA ペアあたり 2 本以上を推奨。'
             'スペア不足はアラートの対象となる。'],
            ['ADP（ルートデータ\nパーティショニング）',
             'エントリ機ではルート用に専有ドライブを使わず、'
             '全ドライブを分割してルート領域とデータ領域を切り出す。'
             '実効容量が大きく改善する。'],
            ['ローカル階層の数',
             'HA ペアの各ノードに最低 1 つのデータ用ローカル階層を作る。'
             'ノード間で容量を均等に配分し、負荷を分散させる。'],
            ['容量の空き',
             'ローカル階層の使用率は 85%（オールフラッシュでは 90%）を'
             '超えないよう運用する。空きが少ないと'
             '書き込み性能と再配置効率が落ちる。'],
        ],
        widths=[22, 78], caption='表12-2　ストレージ設計の指針')

    b.h2('SVM とボリュームの設計')
    b.table(
        ['項目', '設計の考え方'],
        [
            ['SVM の分割単位',
             '業務システム単位、または部門単位で分ける。'
             'プロトコルが異なる場合（NAS と SAN）も分けると'
             '権限委譲と障害影響範囲の管理が容易になる。'],
            ['ボリュームサイズ',
             'FlexVol は最大 300TB（プラットフォーム・版数による）。'
             '大容量・多数ファイルの用途では FlexGroup を選ぶ。'],
            ['Snapshot 予約',
             'NAS では既定 5%。SAN では 0% とし、'
             'ボリューム側で容量を確保する運用が一般的。'],
            ['シンプロビジョニング',
             'ボリュームの space-guarantee を none にして'
             'ローカル階層の容量を共有する。'
             '過剰割当（オーバーコミット）の監視が前提。'],
            ['自動拡張',
             'autosize を有効にし、上限と増分を定める。'
             'Snapshot 削除ポリシーと併用する。'],
            ['QoS',
             '重要ワークロードには下限（フロア）、'
             '影響を抑えたいワークロードには上限（シーリング）を設定する。'
             '運用開始時は adaptive QoS から始めるのが扱いやすい。'],
        ],
        widths=[22, 78], caption='表12-3　SVM／ボリューム設計の指針')

    # ================================================== 第13章
    b.h1('クラスタの初期セットアップ')

    b.h2('セットアップの全体フロー')
    b.numbers([
        'ワークシート（表12-1）の情報を揃える。',
        'ノードに管理 IP を割り当て、クラスタを作成する。',
        '残りのノードをクラスタに join する。',
        '（必要な場合）管理 LIF を IPv4 から IPv6 へ変換する。',
        'Active IQ Config Advisor で構成を検証する。',
        'クラスタ全体の時刻を同期する。',
    ])
    b.para('NetApp は System Manager（GUI）によるセットアップを推奨している。'
           'CLI が必要になるのは、9.7 以前の MetroCluster 構成、'
           'または対応機種で IPv6 のみのクラスタを構成する場合である。')

    b.h2('System Manager によるセットアップ')
    b.h3('Windows 端末を使う場合')
    b.numbers([
        'Windows 端末をコントローラと同一サブネットに接続する。'
        'これによりノード管理 IP が自動的に割り当てられる。',
        'エクスプローラの「ネットワーク」を開き、ノードを検出する。',
        'ノードを選択するとクラスタセットアップウィザードが起動する。',
    ])

    b.h3('Windows 以外の端末を使う場合')
    b.numbers([
        'クラスタに参加させるすべてのノードの電源を入れる'
        '（検出を有効にするために必要）。',
        '1 台目のノードのコンソールに接続する。'
        'ノードが起動すると「Welcome to the cluster setup wizard....」が表示される。',
        'AutoSupport の確認に「yes」と入力する（AutoSupport は既定で有効）。',
        '画面の指示に従ってノード管理 IP を割り当てる。',
        'Web ブラウザで https://<ノード管理IP> にアクセスする。'
        'System Manager が残りのノードを自動検出する。',
    ])

    b.h3('System Manager での入力')
    b.numbers([
        '「ストレージシステムの初期化」でクラスタ名と admin パスワードを入力する。',
        '「ネットワーク」でクラスタ管理 IP、サブネットマスク、'
        'ゲートウェイを入力する。',
        'ホスト名解決を使う場合は「ドメインネームサービス（DNS）を使用」を選び、'
        'DNS サーバー情報を入力する。',
        '時刻同期を行う場合は「その他」で「タイムサービス（NTP）を使用」を選び、'
        'NTP サーバー情報を入力する。',
        '「送信」を選択する。',
    ])

    b.h2('CLI によるセットアップ')
    b.h3('1 台目：クラスタの作成')
    b.code('''Welcome to the cluster setup wizard....

Type yes to confirm and continue {yes}: yes

（画面の指示に従ってノード管理 IP を設定）

Do you want to create a new cluster or join an existing cluster? {create, join}:
create

（クラスタ名、admin パスワード、クラスタ管理 LIF、DNS、NTP を対話入力）''',
           caption='リスト13-1　クラスタ作成ウィザード')

    b.code('''cluster1::> cluster show
Node                  Health  Eligibility
--------------------- ------- ------------
cluster1-01           true    true''',
           caption='リスト13-2　1 台目の状態確認')

    b.h3('2 台目以降：クラスタへの join')
    b.para('ノードは 1 台ずつ join する。'
           '1 台の join が完了し、クラスタのメンバーになってから'
           '次のノードの join を開始する。')
    b.code('''Do you want to create a new cluster or join an existing cluster? {create, join}:
join

（画面の指示に従ってノードをセットアップし、クラスタに参加させる）

cluster1::> cluster show
Node                  Health  Eligibility
--------------------- ------- ------------
cluster1-01           true    true
cluster1-02           true    true''',
           caption='リスト13-3　2 台目の join と確認')

    b.note('入力した値を後から変更したい場合は、'
           '「cluster setup」コマンドでセットアップウィザードを'
           '再度呼び出せる。')

    b.h2('セットアップ直後の確認')
    b.code('''# クラスタとノードの健全性
cluster show
cluster ring show                      # レプリケーションリングの状態
system node show
storage failover show                  # HA の有効化状態

# ネットワーク
network interface show
network port show
network port broadcast-domain show
network route show

# 時刻
cluster time-service ntp server show
cluster date show

# ディスクとローカル階層
storage disk show -container-type spare
storage aggregate show

# ライセンス
system license show''',
           caption='リスト13-4　セットアップ直後の確認コマンド')

    b.h2('時刻同期')
    b.para('クラスタ全体の時刻がずれていると、'
           'SMB 接続や Kerberos 認証が失敗する。'
           'セットアップ後に必ず同期状態を確認する。')
    b.code('''# NTP サーバーの追加
cluster time-service ntp server create -server ntp1.example.local
cluster time-service ntp server create -server ntp2.example.local

# タイムゾーン
cluster date modify -timezone Asia/Tokyo

# 確認
cluster time-service ntp server show
cluster date show''',
           caption='リスト13-5　NTP の設定')

    b.h2('Active IQ Config Advisor による構成検証')
    b.para('全ノードの join が完了したら、Active IQ Config Advisor を'
           '実行して構成上の一般的な誤りを検出する。'
           'ケーブリング誤り、設定の非推奨値、'
           'ファームウェア不整合などがここで見つかる。'
           '検出結果は構築完了報告書に添付する。')

    b.h2('CLI の基本操作')
    b.table(
        ['操作', 'コマンド／キー'],
        [
            ['コマンド候補の表示', 'Tab キー、または「?」'],
            ['ディレクトリ移動', 'storage aggregate（と入力して Enter）→ '
                                 '「..」で上位へ、「top」で最上位へ'],
            ['特権レベルの変更',
             'set -privilege advanced（元に戻すのは set -privilege admin）'],
            ['出力行数の制限解除', 'set -rows 0'],
            ['出力を CSV 的に整形', 'コマンド -fields <列名1>,<列名2>'],
            ['行数の多い出力の一時停止解除', 'set -showallfields true'],
            ['直前コマンドの再実行', '上矢印キー'],
            ['オンラインヘルプ', 'man <コマンド>、または コマンド -?'],
            ['シェルの切り替え',
             'clustershell（既定）／nodeshell（system node run -node <node>）／'
             'systemshell（advanced 権限、サポート指示時のみ）'],
        ],
        widths=[26, 74], caption='表13-1　ONTAP CLI の基本操作')

    b.note('systemshell は NetApp サポートの指示があるときだけ使用する。'
           '通常運用でこのシェルに入る必要はなく、'
           '誤操作はシステムを破壊しうる。', kind='warn')

    # ================================================== 第14章
    b.h1('ライセンスと初期セキュリティ設定')

    b.h2('ライセンスの投入')
    b.para('ONTAP 9.10.1 以降、機能ライセンスは'
           'NetApp License File（NLF）形式で提供される。'
           'NLF はクラスタのシリアル番号に紐づき、'
           '複数機能をまとめて含む。')
    b.code('''# NLF の投入（ファイルの内容を貼り付けるか、URI を指定）
system license add -use-license-file true

# 状態確認
system license show
system license show-status
system license entitlement-risk show''',
           caption='リスト14-1　ライセンスの投入と確認')

    b.table(
        ['ライセンス種別', '説明'],
        [
            ['license', '永続ライセンス。ノードに紐づく'],
            ['site', 'サイトライセンス。クラスタ全体で有効'],
            ['demo / evaluation', '評価用。有効期限がある'],
            ['capacity', '容量ベース。使用量に応じて課金'],
        ],
        widths=[26, 74], caption='表14-1　ライセンスの種別')

    b.h2('管理者アカウントと RBAC')
    b.code('''# 管理者アカウントの一覧
security login show

# 個人アカウントの作成（公開鍵認証）
security login create -user-or-group-name ops_tanaka -application ssh \\
  -authentication-method publickey -role admin
security login publickey create -username ops_tanaka -index 0 \\
  -publickey "ssh-ed25519 AAAA..."

# 読み取り専用ロールの付与（監視用）
security login create -user-or-group-name monitor01 -application ontapi \\
  -authentication-method password -role readonly

# ログイン試行の制限とセッション設定
security login role config modify -role admin -username-minlength 3 \\
  -passwd-minlength 12 -passwd-min-special-chars 1
security session limit show''',
           caption='リスト14-2　管理者アカウントの作成')

    b.note('admin アカウントの共有使用は避け、'
           '作業者ごとに個人アカウントを作成する。'
           '監査ログ（security audit log）で'
           '「誰が何をしたか」を追跡できる状態を作ることが目的である。')

    b.h2('管理通信の保護')
    b.code('''# SSH のログインセキュリティ設定
security ssh show
security ssh modify -vserver cluster1 -max-authentication-retry-count 3

# Telnet / RSH は無効のままにする（既定で無効）
security protocol show

# HTTPS 証明書の確認と CA 署名証明書への入れ替え
security certificate show -type server
security certificate generate-csr -common-name cluster1.example.local \\
  -size 2048 -country JP -state Tokyo -organization "Example Corp" \\
  -unit "IT" -email-addr admin@example.com
# （CA から発行された証明書を install）
security certificate install -type server -vserver cluster1

# HSTS（ONTAP 9.17.1 以降）
system services web modify -hsts-enabled true''',
           caption='リスト14-3　管理通信の保護')

    b.h2('ログインバナーと MOTD')
    b.code('''security login banner modify -vserver cluster1 -message \\
"This system is for authorized users only. All activity is monitored."

security login motd modify -vserver cluster1 -message "cluster1 - Production"''',
           caption='リスト14-4　バナーの設定')

    b.h2('AutoSupport の設定')
    b.para('AutoSupport はセットアップ時に既定で有効になるが、'
           '送信方式と宛先を環境に合わせて設定する必要がある。'
           '詳細な運用は第26章で述べる。')
    b.code('''# HTTPS 送信（推奨）
system node autosupport modify -node * -state enable -support enable \\
  -transport https -mail-hosts smtp.example.local \\
  -from ontap-cluster1@example.com \\
  -to storage-admin@example.com -noteto oncall@example.com \\
  -proxy-url http://proxy.example.local:8080

# 設定確認と疎通テスト
system node autosupport show -node * -instance
system node autosupport check show
system node autosupport invoke -node * -type test -message "initial setup test"
system node autosupport history show -node * -seq-num *''',
           caption='リスト14-5　AutoSupport の設定')

    b.note('AutoSupport が NetApp に届いていないと、'
           '障害時のサポート対応が大幅に遅れる。'
           '「system node autosupport check show」がすべて ok であること、'
           'テスト送信の history が「Sent Successful」になることを'
           '構築完了条件に含めること。')

    # ================================================== 第15章
    b.h1('ネットワーク構成')

    b.h2('物理ポートの確認')
    b.code('''network port show
network port show -fields node,port,link,mtu,speed-oper,broadcast-domain

# ポートの状態が down のものがないか確認
network port show -link down''',
           caption='リスト15-1　物理ポートの確認')

    b.h2('インターフェイスグループと VLAN')
    b.code('''# LACP の ifgrp 作成（データ用）
network port ifgrp create -node cluster1-01 -ifgrp a0a \\
  -distr-func port -mode multimode_lacp
network port ifgrp add-port -node cluster1-01 -ifgrp a0a -port e3a
network port ifgrp add-port -node cluster1-01 -ifgrp a0a -port e3b

# VLAN ポートの作成
network port vlan create -node cluster1-01 -vlan-name a0a-120

# 確認
network port ifgrp show
network port vlan show''',
           caption='リスト15-2　ifgrp と VLAN の作成')

    b.h2('ブロードキャストドメインとサブネット')
    b.code('''# ブロードキャストドメインの作成（MTU 9000）
network port broadcast-domain create -broadcast-domain bd_nfs -mtu 9000 \\
  -ports cluster1-01:a0a-120,cluster1-02:a0a-120

# サブネットの定義（LIF 作成時の IP 自動割当に使う）
network subnet create -subnet-name sn_nfs_a -broadcast-domain bd_nfs \\
  -subnet 192.168.20.0/24 -gateway 192.168.20.1 \\
  -ip-ranges 192.168.20.28-192.168.20.35

network port broadcast-domain show
network subnet show''',
           caption='リスト15-3　ブロードキャストドメインとサブネット')

    b.h2('LIF の作成')
    b.table(
        ['プロトコル', 'サービスポリシー', 'フェイルオーバー', 'ノードあたりの本数'],
        [
            ['NFS / SMB', 'default-data-files', 'あり（同一ブロードキャスト'
                                                'ドメイン内）', '1〜2'],
            ['iSCSI', 'default-data-blocks', 'なし（ホスト側マルチパス）',
             '2（別サブネット × 2）'],
            ['NVMe/TCP', 'default-data-nvme-tcp', 'なし（ネイティブ NVMe マルチパス）',
             '2（別サブネット × 2）'],
            ['S3', 'default-data-s3', 'あり', '1〜2'],
            ['クラスタ間（SnapMirror）', 'default-intercluster', 'あり', '1'],
        ],
        widths=[16, 26, 34, 24], caption='表15-1　プロトコル別の LIF 設計')

    b.code('''# NFS 用データ LIF（サブネットから自動割当）
network interface create -vserver svm_nfs01 -lif lif_nfs01_n1_01 \\
  -service-policy default-data-files -home-node cluster1-01 \\
  -home-port a0a-120 -subnet-name sn_nfs_a -auto-revert true

# iSCSI 用データ LIF（フェイルオーバーさせない）
network interface create -vserver svm_san01 -lif lif_iscsi_n1_a \\
  -service-policy default-data-blocks -home-node cluster1-01 \\
  -home-port a0a-130 -address 192.168.20.28 -netmask 255.255.255.0 \\
  -failover-policy disabled

# クラスタ間 LIF（SnapMirror 用）
network interface create -vserver cluster1 -lif lif_ic_n1 \\
  -service-policy default-intercluster -home-node cluster1-01 \\
  -home-port a0a-110 -address 192.168.30.21 -netmask 255.255.255.0

# 確認
network interface show
network interface show -failover
network interface show -fields curr-node,curr-port,is-home''',
           caption='リスト15-4　LIF の作成')

    b.h2('ルーティング')
    b.code('''# SVM ごとにデフォルトゲートウェイを設定
network route create -vserver svm_nfs01 -destination 0.0.0.0/0 \\
  -gateway 192.168.20.1

network route show
network route show-lifs

# 到達性の確認
network ping -lif lif_nfs01_n1_01 -vserver svm_nfs01 \\
  -destination 192.168.20.31''',
           caption='リスト15-5　ルーティングの設定と疎通確認')

    b.h2('ネットワーク構成の確認')
    b.code('''# LIF が home ポートにいるか（is-home が false なら要調査）
network interface show -fields is-home,curr-node,curr-port

# フェイルオーバーグループとターゲットの確認
network interface failover-groups show
network interface show -failover

# ポートの到達性（ブロードキャストドメイン内の整合性）
network port reachability show
network port reachability repair -node <node> -port <port>''',
           caption='リスト15-6　ネットワーク構成の検証')

    b.note('「network port reachability show」で status が'
           'ok でないポートは、ケーブリング誤りまたは'
           'スイッチ側 VLAN 設定の誤りを示す。'
           '本番稼働前に必ず解消すること。')

    # ================================================== 第16章
    b.h1('物理ストレージ構成')

    b.h2('ディスクの確認と所有権')
    b.code('''# ディスク一覧
storage disk show
storage disk show -container-type spare          # 未使用（スペア）
storage disk show -container-type unassigned     # 所有者未割当

# ディスク所有権の自動割当ポリシー確認
storage disk option show

# 手動での所有権割当
storage disk assign -disk 1.0.12 -owner cluster1-01

# シェルフの確認
storage shelf show
storage shelf show -connectivity''',
           caption='リスト16-1　ディスクと所有権の確認')

    b.h2('RAID とローカル階層')
    b.table(
        ['RAID タイプ', 'パリティ数', '耐故障台数', '適用の目安'],
        [
            ['RAID-DP', '2', '2 台', '既定。多くの構成で採用'],
            ['RAID-TEC', '3', '3 台', '大容量ドライブ、再構築時間が長い構成'],
            ['RAID4', '1', '1 台', '一部の小規模構成のみ'],
        ],
        widths=[20, 14, 16, 50], caption='表16-1　RAID タイプ',
        align_center_cols=[1, 2])

    b.code('''# 自動プロビジョニングによる作成（推奨。最適な構成を ONTAP が提示）
storage aggregate auto-provision -verbose
storage aggregate auto-provision

# 手動作成
storage aggregate create -aggregate aggr1_n1 -node cluster1-01 \\
  -diskcount 23 -raidtype raid_dp -maxraidsize 20

# 確認
storage aggregate show
storage aggregate show-status -aggregate aggr1_n1
storage aggregate show-spare-disks
storage aggregate show -fields storage-type,raidtype,size,usedsize,availsize''',
           caption='リスト16-2　ローカル階層の作成')

    b.h2('ローカル階層の管理コマンド')
    b.table(
        ['目的', 'コマンド'],
        [
            ['基本情報と状態の表示', 'storage aggregate show'],
            ['ディスク情報と状態の表示', 'storage aggregate show-status'],
            ['ノード別のスペアディスク表示', 'storage aggregate show-spare-disks'],
            ['ルート用ローカル階層の表示', 'storage aggregate show -has-mroot true'],
            ['使用ストレージ種別の表示', 'storage aggregate show -fields storage-type'],
            ['オンライン化', 'storage aggregate online'],
            ['オフライン化', 'storage aggregate offline'],
            ['制限状態にする', 'storage aggregate restrict'],
            ['名前変更', 'storage aggregate rename'],
            ['RAID タイプの変更', 'storage aggregate modify -raidtype'],
            ['削除', 'storage aggregate delete'],
            ['容量使用状況の表示', 'storage aggregate show-space'],
        ],
        widths=[36, 64], caption='表16-2　ローカル階層の管理コマンド')

    b.h2('容量の確認')
    b.code('''# ローカル階層の容量内訳
storage aggregate show-space -aggregate aggr1_n1

# ボリュームの容量
volume show-space -vserver svm_nfs01 -volume vol_appdata_001

# クラスタ全体の容量サマリ
storage aggregate show -fields size,usedsize,availsize,percent-used

# ディスク使用状況
storage disk show -fields disk,type,usable-size,container-type,owner''',
           caption='リスト16-3　容量の確認')

    b.note('ONTAP の容量表示は、RAID パリティ、'
           'ライトアンカーブロック、Snapshot 予約、'
           'ローカル階層のメタデータを差し引いた値である。'
           'ドライブの公称容量の合計と実効容量は一致しない。'
           '容量設計では NetApp Hardware Universe の'
           '実効容量値を使用すること。')

    # ================================================== 第17章
    b.h1('SVM の作成とプロトコル設定')

    b.h2('SVM の作成')
    b.code('''# NAS 用 SVM
vserver create -vserver svm_nfs01 -rootvolume svm_nfs01_root \\
  -aggregate aggr1_n1 -rootvolume-security-style unix \\
  -language C.UTF-8

# SAN 用 SVM
vserver create -vserver svm_san01 -rootvolume svm_san01_root \\
  -aggregate aggr1_n1 -rootvolume-security-style unix

# 使用可能なローカル階層を SVM に割り当てる
vserver add-aggregates -vserver svm_nfs01 -aggregates aggr1_n1,aggr1_n2

vserver show
vserver show -instance -vserver svm_nfs01''',
           caption='リスト17-1　SVM の作成')

    b.table(
        ['セキュリティスタイル', '意味', '適用先'],
        [
            ['unix', 'UNIX のパーミッションと NFSv4 ACL で制御',
             'Linux/UNIX からの NFS アクセス専用'],
            ['ntfs', 'NTFS ACL で制御', 'Windows からの SMB アクセス専用'],
            ['mixed', 'ファイルごとに最後に設定した方式が有効',
             '原則として使用しない（権限の追跡が困難になる）'],
            ['unified', 'NFSv4 ACL と NTFS ACL の統一モデル',
             'FlexGroup／マルチプロトコルの一部用途'],
        ],
        widths=[16, 42, 42], caption='表17-1　ボリュームのセキュリティスタイル')

    b.h2('NFS の有効化')
    b.code('''# NFS サービスの作成（v3 と v4.1 を有効化）
vserver nfs create -vserver svm_nfs01 -access true \\
  -v3 enabled -v4.0 disabled -v4.1 enabled -v4.2 enabled \\
  -v4-id-domain example.local

# NFSv4.1 の pNFS / セッショントランキング（必要に応じて）
vserver nfs modify -vserver svm_nfs01 -v4.1-pnfs disabled

vserver nfs show -vserver svm_nfs01
vserver nfs status -vserver svm_nfs01''',
           caption='リスト17-2　NFS の有効化')

    b.note('ONTAP 9.19.1 以降、NFSv4.2 は NFSv4.1 と独立して'
           '制御でき、NFS サービス新規作成時は既定で有効になる。'
           'クライアント側が NFSv4.2 に対応していない場合でも'
           'ネゴシエーションで下位バージョンに落ちるが、'
           '不要なら明示的に disabled にしておくと'
           '切り分けが容易になる。')

    b.h2('エクスポートポリシーの作成')
    b.code('''# ポリシーの作成
vserver export-policy create -vserver svm_nfs01 -policyname ep_appsv

# ルールの追加（クライアント IP を限定し、root を squash しない）
vserver export-policy rule create -vserver svm_nfs01 -policyname ep_appsv \\
  -clientmatch 192.168.20.31 -rorule sys -rwrule sys -superuser sys \\
  -protocol nfs3,nfs4 -ruleindex 1 -anon 65534

# 複数ホストをまとめる場合はサブネットまたはカンマ区切りで指定
vserver export-policy rule create -vserver svm_nfs01 -policyname ep_appsv \\
  -clientmatch 192.168.20.0/24 -rorule sys -rwrule sys -superuser none \\
  -protocol nfs3,nfs4 -ruleindex 2

vserver export-policy rule show -vserver svm_nfs01 -policyname ep_appsv''',
           caption='リスト17-3　エクスポートポリシーの作成')

    b.table(
        ['パラメータ', '意味', '設定の指針'],
        [
            ['clientmatch', '適用対象クライアント（IP、サブネット、'
                            'ホスト名、netgroup）',
             '必要最小限に限定する。0.0.0.0/0 は使わない'],
            ['rorule', '読み取り時に許可する認証方式',
             '通常 sys（AUTH_SYS）。Kerberos なら krb5 / krb5i / krb5p'],
            ['rwrule', '書き込み時に許可する認証方式', '同上'],
            ['superuser', 'クライアントの root を root として扱うか',
             'DB サーバーなど root アクセスが必要な場合のみ sys。'
             '既定の none では root が anon にマップされる'],
            ['anon', 'マップ先の UID', '通常 65534（nobody）'],
            ['protocol', '許可するプロトコル', 'nfs3、nfs4 など必要なものだけ'],
        ],
        widths=[14, 36, 50], caption='表17-2　エクスポートルールの主なパラメータ')

    b.note('superuser を安易に sys にしないこと。'
           'クライアント側の root がストレージ上のすべてのファイルを'
           '操作できるようになる。Oracle のような'
           'root 権限を要求する用途に限定し、'
           'clientmatch と併せて対象を絞る。', kind='warn')

    b.h2('iSCSI の有効化')
    b.code('''# iSCSI サービスの作成と開始
vserver iscsi create -vserver svm_san01
vserver iscsi show -vserver svm_san01

# ターゲット名（IQN）の確認
vserver iscsi show -vserver svm_san01 -fields target-name

# iSCSI インターフェイスの確認（LIF は第15章で作成済み）
vserver iscsi interface show -vserver svm_san01''',
           caption='リスト17-4　iSCSI の有効化')

    b.h2('NVMe の有効化')
    b.code('''# NVMe サービスの作成
vserver nvme create -vserver svm_san01
vserver nvme show -vserver svm_san01

# NVMe サブシステムの作成（OS タイプを正しく指定する）
vserver nvme subsystem create -vserver svm_san01 \\
  -subsystem nvme_appsv01 -ostype linux

# ホスト NQN の登録（ホストの /etc/nvme/hostnqn の値）
vserver nvme subsystem host add -vserver svm_san01 \\
  -subsystem nvme_appsv01 \\
  -host-nqn nqn.2014-08.org.nvmexpress:uuid:4c4c4544-0056-5410-8048-c7c04f425633

vserver nvme subsystem host show -vserver svm_san01''',
           caption='リスト17-5　NVMe の有効化とサブシステム作成')

    b.h2('SMB の有効化（概要）')
    b.code('''# Active Directory ドメインへの参加
vserver cifs create -vserver svm_smb01 -cifs-server SVMSMB01 \\
  -domain example.local -ou "OU=Storage,DC=example,DC=local"

vserver cifs show -vserver svm_smb01
vserver cifs security show -vserver svm_smb01''',
           caption='リスト17-6　SMB の有効化')

    b.note('SMB を有効化するには、クラスタの時刻が'
           'Active Directory ドメインコントローラと'
           '5 分以内に同期している必要がある。'
           'NTP 設定を先に完了させること。')

    # ================================================== 第18章
    b.h1('ボリューム／LUN／ネームスペースのプロビジョニング')

    b.h2('NAS 用ボリュームの作成')
    b.code('''# FlexVol の作成（ジャンクションパスで名前空間に接続）
volume create -vserver svm_nfs01 -volume vol_appdata_001 \\
  -aggregate aggr1_n1 -size 2TB -state online \\
  -policy ep_appsv -security-style unix -unix-permissions 0755 \\
  -junction-path /appdata -space-guarantee none \\
  -percent-snapshot-space 5 -snapshot-policy default \\
  -autosize-mode grow -max-autosize 4TB

volume show -vserver svm_nfs01
volume show -vserver svm_nfs01 -fields junction-path,size,available,policy''',
           caption='リスト18-1　NAS 用 FlexVol の作成')

    b.code('''# FlexGroup の作成（大容量・多数ファイル向け）
volume create -vserver svm_nfs01 -volume vol_bigdata \\
  -aggr-list aggr1_n1,aggr1_n2 -aggr-list-multiplier 4 \\
  -size 100TB -junction-path /bigdata -security-style unix \\
  -space-guarantee none -policy ep_appsv

volume show -vserver svm_nfs01 -volume vol_bigdata -fields is-flexgroup''',
           caption='リスト18-2　FlexGroup の作成')

    b.h2('ジャンクションパスと名前空間')
    b.para('NAS の名前空間は SVM のルートボリュームを起点とする'
           'ツリー構造である。ボリュームをジャンクションパスで'
           'マウントすることで、クライアントからは'
           '1 つのディレクトリツリーとして見える。')
    b.code('''# 名前空間の確認
volume show -vserver svm_nfs01 -fields junction-path,junction-active

# 既存ボリュームのマウント／アンマウント
volume mount -vserver svm_nfs01 -volume vol_appdata_001 -junction-path /appdata
volume unmount -vserver svm_nfs01 -volume vol_appdata_001''',
           caption='リスト18-3　ジャンクションパスの操作')

    b.note('SVM のルートボリュームは名前空間の起点であり、'
           '破損するとその SVM のすべての NAS アクセスが止まる。'
           'ルートボリュームのロードシェアリングミラーを'
           '作成して保護する運用が推奨される'
           '（volume create -type DP ＋ snapmirror create -type LS）。')

    b.h2('SAN 用ボリュームと LUN の作成')
    b.code('''# LUN を格納するボリューム（Snapshot 予約 0%）
volume create -vserver svm_san01 -volume vol_lun_appsv01 \\
  -aggregate aggr1_n1 -size 1TB -state online \\
  -space-guarantee none -percent-snapshot-space 0 \\
  -snapshot-policy none

# LUN の作成（ostype は接続するホスト OS に合わせる）
lun create -vserver svm_san01 -path /vol/vol_lun_appsv01/lun_appsv01_db_01 \\
  -size 500GB -ostype linux -space-reserve disabled

lun show -vserver svm_san01
lun show -vserver svm_san01 -fields path,size,ostype,mapped,serial-hex''',
           caption='リスト18-4　LUN の作成')

    b.h2('igroup と LUN マッピング')
    b.code('''# イニシエータグループの作成（ホストの IQN を登録）
lun igroup create -vserver svm_san01 -igroup ig_appsv01 \\
  -protocol iscsi -ostype linux \\
  -initiator iqn.1994-05.com.redhat:appsv01

# 複数ホストのクラスタ構成では全ホストの IQN を追加
lun igroup add -vserver svm_san01 -igroup ig_appsv01 \\
  -initiator iqn.1994-05.com.redhat:appsv02

# LUN のマッピング
lun mapping create -vserver svm_san01 \\
  -path /vol/vol_lun_appsv01/lun_appsv01_db_01 -igroup ig_appsv01 -lun-id 0

lun igroup show -vserver svm_san01
lun mapping show -vserver svm_san01''',
           caption='リスト18-5　igroup と LUN マッピング')

    b.note('ostype を誤ると I/O のアライメントがずれて'
           '性能が大きく劣化する。Linux ホストには必ず'
           'linux を指定する。igroup と LUN の両方で'
           'ostype の指定があることに注意する。')

    b.h2('NVMe ネームスペースの作成')
    b.code('''# ネームスペース用ボリューム
volume create -vserver svm_san01 -volume vol_ns_appsv01 \\
  -aggregate aggr1_n2 -size 1TB -space-guarantee none \\
  -percent-snapshot-space 0

# ネームスペースの作成
vserver nvme namespace create -vserver svm_san01 \\
  -path /vol/vol_ns_appsv01/ns_appsv01_01 -size 500GB -ostype linux

# サブシステムへのマッピング
vserver nvme subsystem map add -vserver svm_san01 \\
  -subsystem nvme_appsv01 -path /vol/vol_ns_appsv01/ns_appsv01_01

vserver nvme namespace show -vserver svm_san01
vserver nvme subsystem map show -vserver svm_san01''',
           caption='リスト18-6　NVMe ネームスペースの作成')

    b.h2('qtree とクォータ')
    b.code('''# qtree の作成（ボリューム内の管理単位）
volume qtree create -vserver svm_nfs01 -volume vol_appdata_001 \\
  -qtree proj_a -security-style unix -unix-permissions 0775

# クォータポリシールールの作成
volume quota policy rule create -vserver svm_nfs01 -policy-name default \\
  -volume vol_appdata_001 -type tree -target proj_a \\
  -disk-limit 500GB -threshold 450GB

# クォータの有効化
volume quota on -vserver svm_nfs01 -volume vol_appdata_001 -foreground
volume quota report -vserver svm_nfs01 -volume vol_appdata_001''',
           caption='リスト18-7　qtree とクォータ')

    # ================================================== 第19章
    b.h1('ストレージ効率化と容量管理')

    b.h2('効率化機能の概要')
    b.table(
        ['機能', '内容', '既定の動作'],
        [
            ['重複排除\n（deduplication）',
             'ボリューム内（および一部プラットフォームでは'
             'ローカル階層全体）の同一ブロックを 1 つにまとめる',
             'AFF ではインラインで常時有効'],
            ['圧縮\n（compression）',
             'データを圧縮して格納する。'
             'インライン（書き込み時）とバックグラウンドがある',
             'AFF ではインライン圧縮が有効'],
            ['コンパクション\n（compaction）',
             '4KB 未満の小さな I/O を 1 つの 4KB ブロックに詰め込む',
             'AFF では有効'],
            ['シンプロビジョニング',
             '実使用量のみローカル階層から消費する',
             'space-guarantee none で有効'],
            ['FlexClone',
             'Snapshot を元にボリューム／ファイル／LUN の'
             '書き込み可能な複製を瞬時に作成する。'
             '差分のみ容量を消費する',
             'ライセンスが必要'],
            ['FabricPool',
             'アクセス頻度の低いブロックを'
             'S3 互換オブジェクトストレージへ自動階層化する',
             '設定により有効化'],
        ],
        widths=[16, 62, 22], caption='表19-1　ストレージ効率化機能')

    b.code('''# 効率化の状態確認
volume efficiency show -vserver svm_nfs01
volume efficiency show -vserver svm_nfs01 -volume vol_appdata_001 -instance

# 効果の確認
volume show -vserver svm_nfs01 -volume vol_appdata_001 \\
  -fields sis-space-saved,sis-space-saved-percent,compression-space-saved

# ストレージ効率化ポリシーの適用
volume efficiency modify -vserver svm_nfs01 -volume vol_appdata_001 \\
  -policy auto -compression true -inline-compression true''',
           caption='リスト19-1　効率化機能の確認と設定')

    b.h2('容量監視の考え方')
    b.table(
        ['監視対象', 'しきい値の目安', '超過時の対応'],
        [
            ['ローカル階層の使用率', '警告 80% / 危険 85〜90%',
             'ボリュームの移動、不要ボリュームの削除、容量増設'],
            ['ボリュームの使用率', '警告 80% / 危険 90%',
             'autosize による拡張、Snapshot の整理'],
            ['Snapshot 予約の使用率', '警告 90%',
             '古い Snapshot の削除、予約率の見直し'],
            ['シンプロビジョニングの\nオーバーコミット率',
             'ローカル階層あたり 150〜200% を上限目安',
             '割当の見直し、容量増設'],
            ['FabricPool の\nクラウド階層使用量', '契約容量の 80%',
             '階層化ポリシーの見直し'],
        ],
        widths=[20, 26, 54], caption='表19-2　容量監視のしきい値')

    b.code('''# 容量の一括確認
storage aggregate show -fields size,usedsize,availsize,percent-used
volume show -fields size,used,available,percent-used,snapshot-reserve-available

# 使用率の高い順に並べる
volume show -vserver * -fields percent-used -sort-by percent-used

# ボリュームの自動拡張設定
volume modify -vserver svm_nfs01 -volume vol_appdata_001 \\
  -autosize-mode grow_shrink -max-autosize 4TB -min-autosize 2TB \\
  -autosize-grow-threshold-percent 85 -autosize-shrink-threshold-percent 50

# Snapshot の自動削除（容量逼迫時）
volume snapshot autodelete modify -vserver svm_nfs01 \\
  -volume vol_appdata_001 -enabled true -trigger volume \\
  -target-free-space 20 -delete-order oldest_first''',
           caption='リスト19-2　容量管理の設定')

    b.note('autosize と snapshot autodelete を両方有効にする場合、'
           'どちらを先に動かすかを -space-mgmt-try-first で指定する。'
           '既定は volume_grow（先に拡張）である。'
           'ローカル階層の空きが枯渇している環境では'
           'snap_delete を先にする方が安全な場合がある。')

    b.h2('FabricPool（階層化）')
    b.code('''# オブジェクトストアの登録（例：StorageGRID）
storage aggregate object-store config create -object-store-name sg_tier1 \\
  -provider-type SGWS -server sg.example.local -container-name ontap-tier \\
  -access-key <key> -secret-password <secret>

# ローカル階層への接続
storage aggregate object-store attach -aggregate aggr1_n1 \\
  -object-store-name sg_tier1

# ボリュームの階層化ポリシー設定
volume modify -vserver svm_nfs01 -volume vol_appdata_001 \\
  -tiering-policy auto -tiering-minimum-cooling-days 31

# 階層化状況の確認
volume show -fields tiering-policy,performance-tier-inactive-user-data
storage aggregate object-store show-space''',
           caption='リスト19-3　FabricPool の設定')

    b.table(
        ['階層化ポリシー', '動作'],
        [
            ['none', '階層化しない。すべて高速階層に保持'],
            ['snapshot-only', 'Snapshot のみを階層化する'],
            ['auto', 'Snapshot と、指定日数アクセスのないユーザーデータを階層化'],
            ['all', 'すべてのデータを即座にクラウド階層へ'],
        ],
        widths=[22, 78], caption='表19-3　FabricPool の階層化ポリシー')
