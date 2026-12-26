#include "core/loop_closing/loop_closing.h"
#include "core/opti_algo/algo_select.h"
#include <iostream>
#include <cmath>
using namespace lightning;
int main(){
    miao::OptimizerConfig config(miao::AlgorithmType::LEVENBERG_MARQUARDT,miao::LinearSolverType::LINEAR_SOLVER_SPARSE_EIGEN,false);
    config.incremental_mode_ = true;
    auto graph=miao::SetupOptimizer<6,3>(config);
    auto a=std::make_shared<miao::VertexSE3>(), b=std::make_shared<miao::VertexSE3>();
    a->SetId(0);b->SetId(1);a->SetFixed(true);
    a->SetEstimate(SE3());b->SetEstimate(SE3());
    graph->AddVertex(a);graph->AddVertex(b);
    auto add=[&](double x) {
        auto edge=std::make_shared<miao::EdgeSE3>();
        edge->SetVertex(0,a);edge->SetVertex(1,b);
        edge->SetMeasurement(SE3(SO3(),Vec3d(x,0,0)));
        edge->SetInformation(Mat6d::Identity());
        graph->AddEdge(edge);
        return edge;
    };
    auto good=add(1.0),bad=add(9.0);
    auto check=[&](int level,double expected) {
        graph->InitializeOptimization(level);
        graph->Optimize(20);
        const Vec3d actual=b->Estimate().translation();
        std::cout<<level<<" "<<expected<<" "<<actual.transpose()<<std::endl;
        if(!actual.allFinite()||(actual-Vec3d(expected,0,0)).norm()>1e-4||a->Estimate().translation().norm()>1e-6)std::exit(1);
    };
    check(0,5);bad->SetLevel(1);check(0,1);check(-1,5);
    check(0,1);bad->SetLevel(0);check(0,5);bad->SetLevel(1);check(0,1);
}
