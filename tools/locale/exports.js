
// Self-contained charts and forms can be read away from the local server.
;(() => {
  let face
  async function resource(path) {
    const response = await fetch('/' + path)
    if (!response.ok) throw Error('无法加载随附的仿宋字体。请检查软件是否完整解压。')
    return response
  }
  async function portableFace() {
    const [ttf, license] = await Promise.all([
      resource('ZhuqueFangsong-Regular.ttf').then(r=>r.blob()).then(P.file64),
      resource('Zhuque-OFL.txt').then(r=>r.text())
    ])
    return '/*\n'+license+'\n*/\n@font-face{font-family:FangSong;src:local("FangSong"),local("仿宋"),url(data:font/ttf;base64,'+ttf+') format("truetype")}*{font-family:FangSong,仿宋,fangsong,serif!important}'
  }
  P.withFangSong = async (source,svg=true) => {
    if (!face) face = portableFace().catch(error=>{face=null;throw error})
    const css = await face
    if (svg) return source.replace('<title>',()=>'<style type="text/css"><![CDATA['+css+']]></style><title>')
    return source.replace('</style>',()=>css+'</style>')
  }
  P.fontDownload = async (name,source,mime) => {
    try { P.download(name,await P.withFangSong(source,mime==='image/svg+xml'),mime) }
    catch (error) { P.toast(error.message,'error') }
  }
})()
