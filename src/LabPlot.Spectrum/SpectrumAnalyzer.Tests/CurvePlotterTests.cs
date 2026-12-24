using LabPlot.Core;

namespace SpectrumAnalyzer.Tests;

public sealed class CurvePlotterTests
{
    public static TheoryData<string, double[], double[], bool, bool> Cases => new()
    {
        { "ascending line", [1, 2, 3], [5, 6, 7], false, true },
        { "descending line", [3, 2, 1], [5, 6, 7], false, true },
        { "markers", [1, 2, 3], [5, 6, 7], true, false },
        { "repeated x", [1, 2, 2, 3], [5, 6, 7, 8], false, false },
        { "x turns back", [1, 2, 1.5], [5, 6, 7], false, false },
        { "non-finite y", [1, 2, 3], [5, double.NaN, 7], false, false },
        { "single point", [1], [5], false, false },
    };

    [Theory]
    [MemberData(nameof(Cases))]
    public void AddCurve_UsesSignalXyOnlyForPlainMonotonicLines(
        string name, double[] xs, double[] ys, bool showsMarkers, bool expectsSignal)
    {
        var plot = new ScottPlot.Plot();
        var originalXs = (double[])xs.Clone();

        var curve = CurvePlotter.AddCurve(plot, xs, ys, showsMarkers);

        Assert.True(expectsSignal == curve is ScottPlot.Plottables.SignalXY, name);
        Assert.Equal(originalXs, xs);
        if (curve is ScottPlot.Plottables.SignalXY)
        {
            // 並べ替えても、点の組と範囲は変わらない
            var limits = curve.GetAxisLimits();
            Assert.Equal((1.0, 3.0, 5.0, 7.0), (limits.Left, limits.Right, limits.Bottom, limits.Top));
        }
    }
}
