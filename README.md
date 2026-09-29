# Linux サーバー／NetApp ONTAP 構築・運用ドキュメント一式

2026-09-22 作成。Word 形式の納品物 2 点と、その生成スクリプト。

## 成果物

| ファイル | 文書番号 | 内容 |
|---|---|---|
| `Linuxサーバー_NetApp構築設定運用手順書_v1.0.docx` | NA-LNX-2026-001 | 本番向け。全4部 35 章。Linux サーバー構築／ONTAP 構築／接続（NFS・iSCSI・NVMe/TCP）／運用（監視・データ保護・性能・HA・アップグレード・障害対応・セキュリティ・自動化）／パラメータシートとチェックリスト |
| `WSL学習環境_NetApp学習ガイド_v1.1.docx` | NA-WSL-2026-001 | 学習向け。全16 章。この端末の WSL2 実測値に基づく環境構築と、WSL 上でできる NetApp 演習5 方式（A〜E）の可否判定と手順。**v1.1 で WSL 2.7.14.0 / カーネル 6.18.33.2 に合わせて実測を全面的に取り直した** |

どちらも Word で開いた後、**Ctrl+A → F9** で目次を更新すること（`<w:updateFields/>` を入れてあるため、開いた時に更新を促される場合もある）。

## 生成方法

```bash
cd build
python build_doc1.py     # 本番手順書
python build_doc2.py     # WSL 学習ガイド
```

- `build/docxbuild.py` — SIer 体裁の docx ビルダー（表紙／改訂履歴／目次フィールド／ヘッダー・フッター／見出し／表／コードブロック／注記枠）
- `build/content/part1_linux.py` 〜 `part5_ops2.py` — 文書1の章別コンテンツ
- `build/content/wsl_part1.py`, `wsl_part2.py` — 文書2の章別コンテンツ
- `build/verify.py` — XML 整形式・見出し数・表幅（9639 DXA 超過）の検査
- `build/render.py` — spire.doc.free で先頭 3 ページを PNG 化（目視確認用）

```bash
python build/verify.py "Linuxサーバー_NetApp構築設定運用手順書_v1.0.docx"
python build/render.py  "WSL学習環境_NetApp学習ガイド_v1.1.docx" <出力先> 3
```

## 学習環境（WSL）とデスクトップショートカット

2026-09-22 に、学習ガイド第6章の「学習専用環境」を実際に作成した。

| 項目 | 値 |
|---|---|
| 学習用ディストリビューション | `NetAppLab`（WSL2） |
| ベース | `OracleLinux_9_1` を `wsl --export` したもの |
| ゴールデンイメージ | `C:\wsl-backup\netapplab_base.tar`（1.93 GB） |
| 実体 | `C:\wsl\NetAppLab\ext4.vhdx` |
| 既定ユーザー | `admin`（uid 1000、wheel 所属） |
| init | systemd（`/etc/wsl.conf` の `[boot] systemd=true`） |

デスクトップのショートカット:

| ショートカット | 動作 |
|---|---|
| NetApp手順書（本番編） | 本番手順書 docx を開く |
| NetApp学習ガイド（WSL編） | WSL 学習ガイド docx を開く |
| NetApp資料フォルダ | 本フォルダを開く |
| ① 起動 NetAppLab（学習用サンドボックス） | 学習用サンドボックスを Windows Terminal で起動 |
| WSL学習環境 リセット（NetAppLab） | `tools\Reset-NetAppLab.ps1` を実行し、NetAppLab をゴールデンイメージから作り直す |
| WSL学習環境（Oracle Linux 9） | `OracleLinux_9_1` を起動 |
| WSL学習環境（AlmaLinux 9） | `AlmaLinux-9` を起動 |
| WSL演習B（NFSサーバー＋クライアント） | 左ペイン=AlmaLinux-9（NFSサーバー役）／右ペイン=OracleLinux_9_1（クライアント役）を分割表示で同時起動 |

リセットはコマンドラインからも実行できる。

```
pwsh -NoProfile -ExecutionPolicy Bypass -File tools\Reset-NetAppLab.ps1 -Force
```

`-Force` を付けない場合は `yes` の入力を求める。NetAppLab 以外のディストリビューションには触れない。

### カーネル 6.18 への更新で変わったこと（2026-09-22 午後）

同日中に WSL が 2.4.11.0（カーネル 5.15.167.4）から 2.7.14.0（カーネル 6.18.33.2）へ更新され、ストレージ関連の可否が反転した。

| 項目 | 5.15 系 | 6.18 系 |
|---|---|---|
| ロード可能モジュール | 14 | 961 |
| `CONFIG_ISCSI_TCP` | is not set | =m |
| `CONFIG_NVME_TCP` / `NVME_FABRICS` | is not set | =m |
| `CONFIG_DM_MULTIPATH` | is not set | =m |
| `CONFIG_SCSI_DH` / `_ALUA` | is not set | =y / =m |
| `CONFIG_TARGET_CORE` / `ISCSI_TARGET` / `NVME_TARGET` | 不可 | =m |
| `CONFIG_NFS_V4_2` | is not set | =y |

NetAppLab で実際に検証した結果:

- **できる**: targetcli で LIO の iSCSI ターゲットを立て、iscsiadm で discovery / login し、`/dev/sdX`（VENDOR=LIO-ORG）として認識させ、`sg_inq -p 0x83` で NAA 識別子を読み、XFS を作ってマウントするところまで
- **できる**: ポータルを 127.0.0.1 と 127.0.0.2 の 2 つにして 2 セッション張り、同じ LUN に 2 デバイス（sdg / sdh）を見せる
- **できない**: dm-multipath によるパス集約。理由は 2 つ
  1. `multipathd.service` の `ConditionVirtualization=!container` で起動がスキップされる（`systemd-detect-virt` が `wsl` を返す）。ドロップインで `ConditionVirtualization=` を空にすれば起動する
  2. WSL のディストリビューションイメージに udev（`udevadm` / `scsi_id`）が無く、`ID_SERIAL` が設定されないため multipath が WWID を取得できず「no paths」になる。`systemd-udev` は systemd 250 と 252 のファイル競合で単体導入できない（ディストリ全体を `dnf update` してからなら解決する可能性があるが未検証）
- **注意**: `/etc/iscsi/initiatorname.iscsi` が WSL イメージに同梱されていないため、`iscsi-iname` で自分で生成する必要がある

## 調査の一次情報

- NetApp 公式ドキュメントは `docs.netapp.com` が WebFetch を 403 で拒否するため、**NetAppDocs GitHub organization の AsciiDoc ソース**（`raw.githubusercontent.com/NetAppDocs/<repo>/main/...`）から取得した。使用したリポジトリは `ontap` / `ontap-sanhost` / `ontap-select` / `ontap-automation`。
- WSL 側の記述は、この端末で実際にコマンドを実行した結果に基づく（文書2 第3章・第16章 表16-3 に採取コマンドを記載）。

## この端末の実測サマリ（2026-09-22）

- Intel N95 4 コア / 15.8GB / C ドライブ空き 約 111GB / Hyper-V 稼働中
- WSL 2.4.11.0、kernel 5.15.167.4-microsoft-standard-WSL2、WSLg 1.0.65
- ディストリビューション: OracleLinux_9_1（既定）／AlmaLinux-9／docker-desktop
- systemd 無効（`/etc/wsl.conf` なし）、cgroup は tmpfs、`/mnt/c` は 9p
- `/dev/kvm` あり、`CONFIG_KVM_INTEL=y`、CPU に vmx
- **カーネル構成の決定的事実**: `CONFIG_NFS_FS=y` / `NFS_V4_1=y` / `NFSD=y` / `CIFS=y` / `SUNRPC_GSS=y` / `XFS_FS=y` は有効。一方 `CONFIG_ISCSI_TCP` / `SCSI_ISCSI_ATTRS` / `NVME_TCP` / `BLK_DEV_NVME` / `DM_MULTIPATH` / `SCSI_DH` / `NFS_V4_2` は **is not set**
  → WSL 標準カーネルでは NFS/SMB は使えるが、iSCSI・NVMe-oF・マルチパスは使えない
- ロード可能モジュールは 14 個のみ（nbd, bonding, dummy, vrf, USB シリアル, ipip, sit, netfilter 一部）。`modprobe` 未導入
- Oracle Linux 9.1 のリポジトリからは nfs-utils / iscsi-initiator-utils / nvme-cli / device-mapper-multipath / ansible-core すべて入手可能（el9_8 系）
