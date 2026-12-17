<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <img src="assets/hero-light.svg" width="100%" alt="Laur3121 — 小さなコンピュータを、静かに冷やす。熱を推定して、必要なときだけファンを回す研究をしています">
</picture>
</p>

高専の専攻科2年です。Raspberry Pi を密に並べると、隣のノードの排熱で温度が上がります。
その影響をカルマンフィルタで推定し、スロットリングを避けながら、ファンをできるだけ回さない制御を研究しています。

## つくったもの

- **[edge-thermal-control](https://github.com/Laur3121/edge-thermal-control)**: 上の研究の本体。熱モデル、状態推定、ファン制御、実験一式（進行中）
- **[liveman-ICMP](https://github.com/Laur3121/liveman-ICMP)**: ICMP パケットを自作して、複数ホストの疎通を同時に見張る監視ツール
- **[歯みがき RPG](https://github.com/Laur3121/hackthon_hacku2026_techtechtechnology)**: Hack U 2026 のチーム作品。ESP32 のファームウェア、API、クラウドを担当
- **[ansible-lemp-dashboard](https://github.com/Laur3121/ansible-lemp-dashboard)**: LEMP 環境と Netdata の監視を Ansible で一括構築（[解説記事](https://qiita.com/Laur/items/20013f8abc98155e21f0)）

## 使っている技術

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <img src="assets/stack-light.svg" width="100%" alt="Raspberry Pi、ESP32、Docker、Kubernetes、Ansible、Nginx、Google Cloud、HyperDX、ClickHouse、Grafana、Superset、Netdata、Python、FastAPI、MySQL、Firebase">
</picture>
</p>

## 監視室

監視ツールが好きなので、自分も監視することにしました。毎朝更新されますが、ほぼ意味はありません。

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/monitor-dark.svg">
  <img src="assets/monitor-light.svg" width="100%" alt="Laur3121 監視室。論文の〆切、深夜 push 率、node-2 の機嫌、push した時刻、ラズパイたちのログ">
</picture>
</p>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/activity-dark.svg">
  <img src="assets/activity-light.svg" width="100%" alt="直近1年の週ごとの contributions と、公開リポジトリの言語の割合">
</picture>
</p>

記事は [Qiita](https://qiita.com/Laur) に書いています。

<details>
<summary>押さないでください</summary>
<br>

<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/full-dark.svg">
  <img src="assets/full-light.svg" width="100%" alt="ファンが全開になり「静かに冷やす。」の文字が吹き飛ぶ">
</picture>
</p>

</details>
