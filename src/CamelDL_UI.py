# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'CamelDL.ui'
##
## Created by: Qt User Interface Compiler version 6.12.0
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QGridLayout, QHBoxLayout, QLabel,
    QLineEdit, QMainWindow, QMenuBar, QSizePolicy,
    QSpacerItem, QStatusBar, QToolButton, QVBoxLayout,
    QWidget)
import res_rc

class CamelDL_UI(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName(u"MainWindow")
        MainWindow.resize(896, 595)
        MainWindow.setStyleSheet(u"QMainWindow {\n"
"    background-color: qradialgradient(\n"
"        cx: 0.5, cy: 0.5,\n"
"        radius: 0.7,         \n"
"        fx: 0.5, fy: 0.5,\n"
"        stop: 0 #2b2b54,     \n"
"        stop: 0.5 #161626,   \n"
"        stop: 1 #0f0f1a      \n"
"    );\n"
"}\n"
"\n"
"QWidget {\n"
"    color: #ffffff;\n"
"}\n"
"\n"
"QMenuBar {\n"
"    background-color: transparent;\n"
"    color: #ffffff;\n"
"    border-bottom: 1px solid rgba(255, 255, 255, 0.1);\n"
"}\n"
"\n"
"QMenuBar::item:selected {\n"
"    background-color: #252535;\n"
"}\n"
"\n"
"QStatusBar {\n"
"    background-color: transparent;\n"
"    color: #a0a0b0;\n"
"}\n"
"\n"
"")
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName(u"centralwidget")
        self.gridLayout = QGridLayout(self.centralwidget)
        self.gridLayout.setObjectName(u"gridLayout")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalSpacer = QSpacerItem(731, 42, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout.addItem(self.horizontalSpacer)

        self.downloadsButton = QToolButton(self.centralwidget)
        self.downloadsButton.setObjectName(u"downloadsButton")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.downloadsButton.sizePolicy().hasHeightForWidth())
        self.downloadsButton.setSizePolicy(sizePolicy)
        self.downloadsButton.setMinimumSize(QSize(45, 45))
        self.downloadsButton.setMaximumSize(QSize(45, 45))
        self.downloadsButton.setStyleSheet(u"QToolButton {\n"
"border: 1px solid #dddddd;\n"
"background: #191929;\n"
"border-radius: 10px;\n"
"}\n"
"\n"
"QToolButton:hover {\n"
"border: 2px solid #ffffff;\n"
"background: #252535;\n"
"}")
        icon = QIcon()
        icon.addFile(u":/images/images/download_icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.downloadsButton.setIcon(icon)
        self.downloadsButton.setIconSize(QSize(24, 24))
        self.downloadsButton.setCheckable(True)
        self.downloadsButton.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.downloadsButton.setAutoRaise(True)

        self.horizontalLayout.addWidget(self.downloadsButton)


        self.gridLayout.addLayout(self.horizontalLayout, 0, 0, 1, 1)

        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalSpacer_3 = QSpacerItem(550, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_2.addItem(self.horizontalSpacer_3)

        self.horizontalSpacer_6 = QSpacerItem(37, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_2.addItem(self.horizontalSpacer_6)

        self.cameldlLogo = QLabel(self.centralwidget)
        self.cameldlLogo.setObjectName(u"cameldlLogo")
        self.cameldlLogo.setEnabled(True)
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.cameldlLogo.sizePolicy().hasHeightForWidth())
        self.cameldlLogo.setSizePolicy(sizePolicy1)
        self.cameldlLogo.setMaximumSize(QSize(300, 352))
        self.cameldlLogo.setPixmap(QPixmap(u":/images/images/cameldl_logo.svg"))
        self.cameldlLogo.setScaledContents(True)

        self.horizontalLayout_2.addWidget(self.cameldlLogo)

        self.horizontalSpacer_2 = QSpacerItem(550, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_2.addItem(self.horizontalSpacer_2)


        self.verticalLayout.addLayout(self.horizontalLayout_2)

        self.verticalSpacer = QSpacerItem(20, 50, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Fixed)

        self.verticalLayout.addItem(self.verticalSpacer)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalSpacer_4 = QSpacerItem(100, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer_4)

        self.searchBar = QLineEdit(self.centralwidget)
        self.searchBar.setObjectName(u"searchBar")
        sizePolicy.setHeightForWidth(self.searchBar.sizePolicy().hasHeightForWidth())
        self.searchBar.setSizePolicy(sizePolicy)
        self.searchBar.setMinimumSize(QSize(300, 50))
        self.searchBar.setMaximumSize(QSize(800, 50))
        font = QFont()
        font.setFamilies([u"FantasqueSansM Nerd Font"])
        font.setPointSize(13)
        self.searchBar.setFont(font)
        self.searchBar.setStyleSheet(u"QLineEdit {\n"
"border: 1px solid #dddddd;\n"
"background: #191929;\n"
"border-radius: 25px;\n"
"padding-right: 25px;\n"
"padding-left: 25px;\n"
"}\n"
"\n"
"QLineEdit:focus {\n"
"border: 2px solid #ffffff;\n"
"background: #1a1a2a;\n"
"padding-right: 24px;\n"
"padding-left: 24px;\n"
"}")

        self.horizontalLayout_3.addWidget(self.searchBar)

        self.horizontalSpacer_5 = QSpacerItem(100, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer_5)


        self.verticalLayout.addLayout(self.horizontalLayout_3)


        self.gridLayout.addLayout(self.verticalLayout, 2, 0, 1, 1)

        self.verticalSpacer_2 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.verticalSpacer_2, 3, 0, 1, 1)

        self.verticalSpacer_3 = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.gridLayout.addItem(self.verticalSpacer_3, 1, 0, 1, 1)

        MainWindow.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 896, 27))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName(u"statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)
    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(QCoreApplication.translate("MainWindow", u"MainWindow", None))
        self.downloadsButton.setText("")
        self.cameldlLogo.setText("")
        self.searchBar.setPlaceholderText(QCoreApplication.translate("MainWindow", u"Search song, album or url", None))
    # retranslateUi

