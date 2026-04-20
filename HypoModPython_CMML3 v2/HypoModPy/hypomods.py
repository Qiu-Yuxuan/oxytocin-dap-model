
import wx
from HypoModPy.hypoparams import *
from HypoModPy.hypodat import *
from threading import Thread
from datetime import datetime
import wx.lib.newevent


# Custom Thread Event
ModThreadCompleteEvent = wx.NewEventType()
EVT_MODTHREAD_COMPLETE = wx.PyEventBinder(ModThreadCompleteEvent, 0)

ModThreadProgressEvent = wx.NewEventType()
EVT_MODTHREAD_PROGRESS = wx.PyEventBinder(ModThreadProgressEvent, 0)

class ModThreadEvent(wx.PyCommandEvent):
    def __init__(self, evtType):
        wx.PyCommandEvent.__init__(self, evtType)


# Mod Class
class Mod(wx.EvtHandler):
    def __init__(self, mainwin, tag):
        wx.EvtHandler.__init__(self)

        self.mainwin = mainwin
        self.tag = tag
        self.type = type
        self.graphload = False
        self.runflag = False

        self.modtools = {}
        self.modbox = None

        self.plotbase = PlotBase(mainwin)
        self.settags = []

        self.Bind(EVT_MODTHREAD_COMPLETE, self.OnModThreadComplete)
        self.Bind(EVT_MODTHREAD_PROGRESS, self.OnModThreadProgress)


    def IoDGraph(self, IoDdata, IoDdataX, label, tag, colour, barshift):
        self.plotbase.AddPlot(PlotDat(IoDdata, 0, 70, 0, 2, label, "barX", 1, colour), tag)
        self.plotbase.GetPlot(tag).xdata = IoDdataX
        self.plotbase.GetPlot(tag).xcount = 7
        self.plotbase.GetPlot(tag).synchx = False
        self.plotbase.GetPlot(tag).barshift  = barshift


    def SetComparisonDisplay(self, graphpanel, plot_tags):
        """
        设置图表面板显示多个图表进行对比
        graphpanel: 目标图表面板
        plot_tags: 图表标签列表，例如 ["datahist5", "modhist5"]
        """
        from HypoModPy.hypograph import GraphDisp
        
        # 创建新的 GraphDisp 包含多个图表
        graphdisp = GraphDisp()
        for tag in plot_tags:
            if tag in self.plotbase.plotstore:
                plot = self.plotbase.plotstore[tag]
                graphdisp.Add(plot)
        
        # 同步所有图表的坐标轴到第一个图表
        if len(graphdisp.plots) > 1:
            first_plot = graphdisp.plots[0]
            for plot in graphdisp.plots[1:]:
                plot.xfrom = first_plot.xfrom
                plot.xto = first_plot.xto
                plot.yfrom = first_plot.yfrom
                plot.yto = first_plot.yto
        
        # 设置给图表面板
        if len(graphdisp.plots) > 0:
            graphpanel.SetFront(graphdisp)


    def AddCombinedPlots(self, graphpanel, plot_list):
        """
        将多个图表添加到同一个图表面板中显示
        plot_list: 列表，每个元素是 (PlotDat 对象, 图表tag)
        """
        if not graphpanel or not plot_list:
            return
        
        # 获取或创建图表显示对象
        graphdisp = graphpanel.GetFrontPlot()
        if graphdisp is None:
            from HypoModPy.hypograph import GraphDisp
            graphdisp = GraphDisp()
            graphpanel.SetFront(graphdisp)
        
        # 添加所有要显示的图表到同一个 GraphDisp
        for plot_data, tag in plot_list:
            graphdisp.Add(plot_data)
            self.plotbase.plotstore[tag] = plot_data


    def OnModThreadComplete(self, event):
        #runmute->Lock();
        #runflag = 0;
        #runmute->Unlock();
        self.mainwin.scalebox.GraphUpdateAll()
        #DiagWrite("Model thread OK\n\n")


    def GetPath(self):
        if self.mainwin.modpath == "": 
            if self.path != "": fullpath = self.path
            else: fullpath = self.mainwin.initpath
        else:
            if self.path != "": fullpath = self.mainwin.modpath + "/" + self.path
            else: fullpath = self.mainwin.modpath

        print("path " + self.path)
        print("fullpath " + fullpath)

        if os.path.exists(fullpath) == False: 
            os.mkdir(fullpath)

        return fullpath
    

    def AddTool(self, toolbox):
        self.modtools[toolbox.tag] = toolbox
        self.mainwin.toolset.AddBox(toolbox)  
        print("AddTool", toolbox.tag, toolbox.boxtag)
      

    def ModStore(self):
        filepath = self.path
        
        # box store
        filename = self.tag + "-box.ini"
        outfile = TextFile(filepath + "/" + filename)
        outfile.Open('w')

        for box in self.modtools.values():
            outfile.WriteLine("{} {} {} {} {} {}".format(box.tag, box.mpos.x, box.mpos.y, box.size.x, box.size.y, box.IsShown()))
            if box.storetag is not None: box.storetag.HistStore()

        outfile.Close()
        print("ModStore OK")

 
    def ModLoad(self):
        filepath = self.path

        # box load
        filename = self.tag + "-box.ini"
        infile = TextFile(filepath + "/" + filename)
        check = infile.Open('r')
        if check == False: 
            print("ModLoad box file not found")
            return
        filetext = infile.ReadLines()

        for line in filetext:
            linedata = line.split(' ')
            boxtag = linedata[0]
            if boxtag in self.modtools.keys():      
                pos = wx.Point(int(linedata[1]), int(linedata[2]))
                size = wx.Size(int(linedata[3]), int(linedata[4]))
                if linedata[5] == 'True\n': visible = True
                else: visible = False
                self.modtools[boxtag].visible = visible
                self.modtools[boxtag].mpos = pos
                self.modtools[boxtag].size = size

        infile.Close()

        for box in self.modtools.values():
            box.SetSize(box.size)
            box.SetPosition(self.mainwin.GetPosition(), self.mainwin.GetSize())
            box.Show(box.visible)

        print("ModLoad OK")


    def GridColumn(self, col):
        return 0


    def GridRow(self, row):
        return 0



class ModThread(Thread):
    def __init__(self, params, mainwin):
        Thread.__init__(self)

        #self.modbox = box
        self.mainwin = mainwin
        self.diag = False

    

