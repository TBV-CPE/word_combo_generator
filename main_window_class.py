from xmlrpc.client import MAXINT
from random import choice, randint
from PyQt6 import QtCore, QtGui
from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QFontDatabase
from PyQt6.QtWidgets import QMainWindow, QPushButton, QHBoxLayout, QLabel, QVBoxLayout, \
    QGridLayout, QWidget, QSpinBox, QSpacerItem, QSizePolicy, QToolBar, QCheckBox
import func_extract_data
from classes.category import Category
from classes.multi_combobox import MultiComboBox
from clickable_label import ClickableLabel

class MainWindow(QMainWindow):
    window_size = 500

    # boolean for cosmetics
    enable_random_font = False
    enable_bold_text = False
    enable_random_colors = False

    # categories
    categories = [
        Category("Adjective", [
            "pertaining",
            "people"
        ]),
        Category("Noun", [
            "act",
            "animal",
            "artifact",
            "attribute",
            "body",
            "cognition",
            "communication",
            "event",
            "feeling",
            "food",
            "group",
            "location",
            "motive",
            "object",
            "person",
            "phenomenon",
            "plant",
            "possession",
            "process",
            "quantity",
            "relation",
            "shape",
            "state",
            "substance",
            "time"
        ]),
        Category("Verb", [
            "body",
            "change",
            "cognition",
            "communication",
            "competition",
            "consumption",
            "contact",
            "creation",
            "emotion",
            "motion",
            "perception",
            "possession",
            "social",
            "stative",
            "weather"
        ]),
        Category("Adverb")
    ]

    # dropdown lists for categories
    cat_labels = []

    # int selector for the number of words for each category
    category_num_selectors = []

    # filters for the categories
    category_filters = []

    # grid layout for result, which needs to be rebuilt each time we generate
    grid_results_layout = QGridLayout()

    def __init__(self):
        super().__init__()
        self.setWindowIcon(QtGui.QIcon('dice_icon.jpg'))
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # menu to use random fonts
        self._create_toolbar()

        # combo num selector to determine how many lines of result to show
        self.combo_num_selector = QSpinBox()

        # window / main layout parameters
        self.setWindowTitle("Word combo generator")
        self.resize(self.window_size, self.window_size)
        self.parent_layout = QVBoxLayout(central_widget)
        self.parent_layout.setAlignment(QtCore.Qt.AlignmentFlag.AlignTop)

        # init and add gen_button/combo_num_selector to the window
        self.init_combo_buttons()
        self.parent_layout.addSpacerItem(QSpacerItem(0, 30, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum))

        # init category buttons as well as their int selector
        self.grid_results_layout = self.init_category_buttons()
        self.parent_layout.addLayout(self.grid_results_layout)

        # show everything
        self.show()

    def init_combo_buttons(self):
        h_layout_combo = QHBoxLayout()

        # gen_button
        gen_button = QPushButton("Generate randomness NOW !")
        gen_button.setFixedWidth(180)
        gen_button.setFixedHeight(30)
        gen_button.clicked.connect(self.on_gen_button_clicked)

        # combo_num_selector
        self.combo_num_selector.setRange(1, MAXINT)
        self.combo_num_selector.setValue(1)
        self.combo_num_selector.setFixedWidth(40)
        self.combo_num_selector.setFixedHeight(30)

        h_layout_combo.addWidget(gen_button)
        h_layout_combo.addWidget(self.combo_num_selector)
        h_layout_combo.setSpacing(20)
        h_layout_combo.setAlignment(QtCore.Qt.AlignmentFlag.AlignHCenter)
        self.parent_layout.addLayout(h_layout_combo)

    def init_category_buttons(self):
        grid_layout = QGridLayout()

        column_index = 0
        for category in self.categories:
            h_layout_category = QHBoxLayout()

            # int selectors
            num_selector = QSpinBox()
            num_selector.setRange(0, MAXINT)
            num_selector.setValue(1)
            num_selector.setFixedWidth(40)
            num_selector.setFixedHeight(20)
            try:
                num_selector.setValue(self.category_num_selectors[column_index].value())
                self.category_num_selectors[column_index] = num_selector
            except:
                self.category_num_selectors.append(num_selector)

            # specific filters for categories
            mcb = None
            if category.name != "Adverb":
                try:
                    mcb = self.category_filters[column_index]["filters"]
                except:
                    mcb = MultiComboBox()
                    # TODO: make that work
                    # mcb.add_all_checkbox()
                    mcb.addItems(category.filters)
                    max_length_string = len(max(category.filters, key=len))
                    mcb.view().setMinimumWidth(max_length_string * 10)
                    filter_obj = {
                        "name": category.name,
                        "filters": mcb
                    }
                    self.category_filters.append(filter_obj)

            # placing the buttons on the row layout
            h_layout_category.addWidget(QLabel(category.name))
            h_layout_category.addWidget(num_selector)
            if category.name != "Adverb":
                h_layout_category.addWidget(mcb)
            h_layout_category.setSpacing(10)
            h_layout_category.addStretch()
            grid_layout.addItem(h_layout_category, 0, column_index)
            column_index += 1

        return grid_layout

    def on_gen_button_clicked(self):
        dict_word = {}

        # get numbers of words for each category
        i = 0
        for category in self.categories:
            dict_word[category.name] = int(self.category_num_selectors[i].text())
            i += 1

        # get the random words
        words_to_display = []
        for i in range(int(self.combo_num_selector.text())):
            dict_word_to_return = {}
            for category_name,numbers in dict_word.items():
                dict_word_to_return[category_name] = func_extract_data.extract_from_source(category_name, numbers, self.get_filters_applied(category_name))
            words_to_display.append(dict_word_to_return)

        # display words
        self.show_words(words_to_display)

    def get_filters_applied(self, category_name):
        for filter_obj in self.category_filters:
            if filter_obj["name"] == category_name:
                return filter_obj["filters"].currentOptions()
        return None

    def show_words(self, list_dict_words):
        # building first row
        new_grid_results_layout = self.init_category_buttons()

        # building rest of grid
        row_index = 1
        for dict_words in list_dict_words:
            column_index = 0
            for category,words in dict_words.items():
                label_widget = self._build_result_font(words)
                label_widget.setAlignment(QtCore.Qt.AlignmentFlag.AlignLeft)
                new_grid_results_layout.addWidget(label_widget, row_index, column_index)
                column_index += 1
            row_index += 1

        # clearing previous result grid widgets
        self._delete_layout_items(self.grid_results_layout)

        # adjusting style
        new_grid_results_layout.setHorizontalSpacing(50)
        new_grid_results_layout.setVerticalSpacing(10)

        # displaying new one
        self.grid_results_layout = new_grid_results_layout
        self.parent_layout.addLayout(self.grid_results_layout)

    def _build_result_font(self, words):
        label = QLabel(" | ".join(words))
        # allow selection by mouse for copy-paste
        label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse | Qt.TextInteractionFlag.TextSelectableByKeyboard)

        if self.enable_random_font:
            font_family = choice(QFontDatabase.families())
            optimal_sizes = QFontDatabase.smoothSizes(font_family, "")
            point_size = min(optimal_sizes if len(optimal_sizes) > 0 else [12], key=lambda x: abs(x - 12))
            font = QFontDatabase.font(font_family, "", point_size)
            label.setFont(font)

        if self.enable_bold_text:
            font = label.font()
            font.setBold(True)
            label.setFont(font)

        if self.enable_random_colors:
            label.setStyleSheet(f"color: rgb({randint(0,245)}, {randint(0,245)}, {randint(0,245)})")

        return label

    def _delete_layout_items(self, layout):
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.setParent(None)
                else:
                    self._delete_layout_items(item.layout())

    def _create_toolbar(self):
        toolbar = QToolBar("My main toolbar")
        toolbar.setIconSize(QSize(16, 16))
        self.addToolBar(toolbar)

        # enable random fonts to be displayed
        self.random_font_checkbox = QCheckBox()
        self.random_font_checkbox.setChecked(False)
        self.random_font_checkbox.clicked.connect(self._on_enable_random_font_clicked)
        toolbar.addWidget(self.random_font_checkbox)
        self._add_space_to_toolbar(toolbar, 5, 10)
        random_font_label = ClickableLabel("Enable random fonts")
        random_font_label.mousePressEvent = self._on_enable_random_font_clicked
        toolbar.addWidget(random_font_label)
        self._add_space_to_toolbar(toolbar, 10, 10)

        # enable characters to get displayed in bold
        self.bold_font_checkbox = QCheckBox()
        self.bold_font_checkbox.setChecked(False)
        self.bold_font_checkbox.clicked.connect(self._on_bold_font_clicked)
        toolbar.addWidget(self.bold_font_checkbox)
        self._add_space_to_toolbar(toolbar, 5, 10)
        bold_label = ClickableLabel("Bold text")
        bold_label.mousePressEvent = self._on_bold_font_clicked
        toolbar.addWidget(bold_label)
        self._add_space_to_toolbar(toolbar, 10, 10)

        # enable characters color to be randomized
        self.colored_font_checkbox = QCheckBox()
        self.colored_font_checkbox.setChecked(False)
        self.colored_font_checkbox.clicked.connect(self._on_colored_font_clicked)
        toolbar.addWidget(self.colored_font_checkbox)
        self._add_space_to_toolbar(toolbar, 5, 10)
        colored_label = ClickableLabel("Colorful")
        colored_label.mousePressEvent = self._on_colored_font_clicked
        toolbar.addWidget(colored_label)

    def _on_enable_random_font_clicked(self, checked):
        if type(checked) != bool and checked is not None:
            checked = not self.random_font_checkbox.isChecked()
            self.random_font_checkbox.setChecked(checked)
        self.enable_random_font = checked

    def _on_bold_font_clicked(self, checked):
        if type(checked) != bool and checked is not None:
            checked = not self.bold_font_checkbox.isChecked()
            self.bold_font_checkbox.setChecked(checked)
        self.enable_bold_text = checked

    def _on_colored_font_clicked(self, checked):
        if type(checked) != bool and checked is not None:
            checked = not self.colored_font_checkbox.isChecked()
            self.colored_font_checkbox.setChecked(checked)
        self.enable_random_colors = checked

    def _add_space_to_toolbar(self, toolbar, width, height):
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        spacer.setFixedSize(width, height)
        toolbar.addWidget(spacer)