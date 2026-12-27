// 如承 OS · 任务栏常驻 AI 助手入口（Win10 浅色风格：白色搜索框 + 圆形 R 按钮）
// 只用 implicitWidth/implicitHeight + anchors，避免 Layout 递归（曾导致面板整体不渲染）
import QtQuick 2.15
import QtQuick.Layouts 1.15
import org.kde.plasma.core 2.0 as PlasmaCore
import org.kde.plasma.plasmoid 2.0

Item {
    id: root
    Layout.minimumWidth: 330
    Layout.preferredWidth: 330
    Layout.maximumWidth: 360
    Layout.minimumHeight: 32
    Layout.preferredHeight: 32
    Layout.maximumHeight: 32
    implicitWidth: 330
    implicitHeight: 32
    Plasmoid.backgroundHints: PlasmaCore.Types.NoBackground
    Plasmoid.preferredRepresentation: Plasmoid.fullRepresentation

    PlasmaCore.DataSource {
        id: executable
        engine: "executable"
        connectedSources: []
        onNewData: function (sourceName) {
            disconnectSource(sourceName);
        }
        function run(cmd) {
            if (connectedSources.indexOf(cmd) === -1) {
                connectSource(cmd);
            }
        }
    }

    function shq(s) {
        return "'" + String(s).replace(/'/g, "'\\''") + "'";
    }
    function launch(args) {
        executable.run("/usr/bin/rucheng-assistant " + args);
    }

    // Win10 风格白色搜索框
    Rectangle {
        id: box
        x: 2
        y: (root.height - height) / 2
        width: root.width - 40
        height: 28
        color: "#ffffff"
        radius: 3
        border.width: 1
        border.color: search.activeFocus ? "#2b67ff" : "#c9d0dd"

        Image {
            id: mag
            x: 7
            anchors.verticalCenter: parent.verticalCenter
            width: 14
            height: 14
            source: "file:///usr/share/rucheng/magnifier.svg"
            sourceSize.width: 28
            sourceSize.height: 28
            smooth: true
        }

        Text {
            id: hint
            x: mag.x + mag.width + 6
            anchors.verticalCenter: parent.verticalCenter
            visible: search.text.length === 0
            text: "问问如承…"
            color: "#7c8698"
            font.pixelSize: 13
        }

        TextInput {
            id: search
            x: mag.x + mag.width + 6
            width: box.width - x - 6
            anchors.verticalCenter: parent.verticalCenter
            color: "#1f2430"
            font.pixelSize: 13
            selectionColor: "#2b67ff"
            selectedTextColor: "#ffffff"
            clip: true
            onAccepted: {
                var t = text.trim();
                text = "";
                if (t.length > 0) {
                    root.launch("--ask " + root.shq(t));
                }
            }
        }

        MouseArea {
            anchors.fill: parent
            z: -1
            onClicked: search.forceActiveFocus()
        }
    }

    // Cortana 风格圆形 R 按钮：打开如承助手面板
    Rectangle {
        id: orb
        x: box.x + box.width + 6
        y: (root.height - height) / 2
        width: 28
        height: 28
        radius: 14
        color: orbArea.containsMouse ? "#e8f0ff" : "#ffffff"
        border.width: 1
        border.color: orbArea.containsMouse ? "#2b67ff" : "#c9d0dd"

        Image {
            anchors.centerIn: parent
            width: 16
            height: 16
            source: "file:///usr/share/icons/hicolor/32x32/apps/rucheng.png"
            sourceSize.width: 32
            sourceSize.height: 32
            smooth: true
        }

        MouseArea {
            id: orbArea
            anchors.fill: parent
            hoverEnabled: true
            cursorShape: Qt.PointingHandCursor
            onClicked: root.launch("")
        }
    }
}
