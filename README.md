# GP do Pastel

Build do simulador, teste de reprodução da corrida e renderização 3D dos replays em 16 partes. A abertura e a primeira volta foram produzidas localmente. Cada parte verifica o resultado físico contra a telemetria gravada, depois gera os clipes de vídeo a 30 fps com o áudio separado. Os valores em levels.json controlam a animação das bocas dos personagens. Os arquivos de áudio não estão incluídos.

Para verificar localmente no Linux com Mesa, Python 3.12, G++ e FFmpeg, instale requirements.txt, crie a pasta tmp, execute bash make e python verify.py. Para compilar uma parte do replay execute python build.py 1, escolhendo um índice de 1 a 16. Licenças das fontes na pasta licenses.
