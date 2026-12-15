# Frontend Next.js

Interface em JavaScript usando o App Router do Next.js.

```text
frontend/
├── app/                 # rotas, layout, metadados e estilos globais
├── components/
│   ├── dashboard/       # coordenação da sessão e integração
│   ├── controls/        # seletores de fonte e configuração
│   ├── video/           # origem, canvas e sobreposição de detecções
│   └── telemetry/       # cartões de métricas e gráficos
├── lib/                 # chamadas HTTP e conexão WebSocket com a API Python
├── .env.local.example   # endereço público do backend local
├── package.json
└── next.config.mjs
```

`DemoDashboard` coordena a sessão e a telemetria. Os componentes ficam agrupados
por função em pastas próprias para facilitar mudanças visuais sem misturar os
controles, a exibição de vídeo e os gráficos.

Copie `.env.local.example` para `.env.local`, instale as versões travadas pelo
lockfile com `npm.cmd ci` e rode `npm.cmd run dev` nesta pasta. O frontend acessa
o backend Python em `http://127.0.0.1:8080`; a chave da EC2 fica configurada
somente no processo Python.
