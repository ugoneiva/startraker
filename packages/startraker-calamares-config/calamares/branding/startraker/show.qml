/* Startraker: apresentação durante a instalação (GPL-3.0-or-later, baseada no exemplo do Calamares) */
import QtQuick 2.15
import calamares.slideshow 1.0

Presentation {
    id: presentation

    Timer {
        interval: 12000
        running: presentation.activatedInCalamares
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    component Tela: Slide {
        property string titulo
        property string texto
        anchors.fill: parent
        Rectangle { anchors.fill: parent; color: "#04121a" }
        Rectangle {
            width: parent.height * 0.5; height: width; radius: width / 2
            anchors.right: parent.right; anchors.rightMargin: -width * 0.2
            anchors.verticalCenter: parent.verticalCenter
            color: "transparent"; border.color: "#ff3b4f"; border.width: 3
        }
        Column {
            anchors.left: parent.left; anchors.leftMargin: 48
            anchors.verticalCenter: parent.verticalCenter
            width: parent.width * 0.62; spacing: 14
            Text { text: titulo; color: "#ffffff"; font.pixelSize: 30; font.bold: true; wrapMode: Text.WordWrap; width: parent.width }
            Text { text: texto; color: "#9fe3ff"; font.pixelSize: 17; wrapMode: Text.WordWrap; width: parent.width; lineHeight: 1.3 }
        }
    }

    Tela { titulo: "Bem-vindo ao Startraker"; texto: "Arch Linux com GNOME, repositórios otimizados do CachyOS e kernel Zen. Enquanto instalamos, veja o que vem pela frente." }
    Tela { titulo: "Sempre atualizado"; texto: "É rolling release: um único \"sudo pacman -Syu\" (ou a loja) mantém o sistema, o kernel e a identidade Startraker em dia." }
    Tela { titulo: "Pronto para jogar"; texto: "Steam, Lutris e Heroic com Proton CachyOS. Use MangoHud para medir FPS e GameMode para tirar o máximo do hardware." }
    Tela { titulo: "Snapshots que salvam"; texto: "O disco usa btrfs com snapper: cada atualização gera um snapshot que você pode escolher no menu de boot se algo der errado." }
    Tela { titulo: "Seus drivers, automaticamente"; texto: "NVIDIA, AMD ou Intel: o driver certo já foi detectado. Para ver o diagnóstico depois, rode \"startraker-hwdetect\"." }

    function onActivate() { presentation.currentSlide = 0 }
    function onLeave() {}
}
